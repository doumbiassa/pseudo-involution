"""
MLP classifier for predicting integer-coefficient pseudo-involutions.

The classifier is a small fully-connected network with 5-d input
(b_2, b_4, c_1, c_3, c_5) and a scalar output that is the probability
of producing an integer-coefficient g at the chosen truncation order.
We deliberately keep the architecture small to avoid overfitting on
a 1024-sample training set, and to keep the model interpretable.

Training pipeline
-----------------
- 70 / 15 / 15 train/val/test split (stratified on the binary label)
- standardise inputs to zero mean, unit variance
- BCEWithLogits loss; positive class weighted to compensate for the
  ~20% positive rate
- Adam optimiser, lr=1e-3
- early stopping on val ROC-AUC, patience 20 epochs
- training metrics: train/val loss, val accuracy, val ROC-AUC
- final test report: accuracy, ROC-AUC, precision/recall on positives

Apple Silicon: uses MPS device when available (the dataset is small
enough that CPU is also fine).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split


def _device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


@dataclass
class TrainConfig:
    hidden: tuple = (32, 32)
    dropout: float = 0.1
    lr: float = 1e-3
    weight_decay: float = 0.0
    batch_size: int = 32
    max_epochs: int = 300
    patience: int = 25
    pos_weight: Optional[float] = None  # if None, auto-compute from training data
    seed: int = 0


@dataclass
class TrainResult:
    test_metrics: dict
    val_history: list[dict] = field(default_factory=list)
    feature_mean: np.ndarray = None
    feature_std: np.ndarray = None
    best_epoch: int = -1


class Classifier(nn.Module):
    """Small MLP with sigmoid output."""

    def __init__(self, in_dim: int = 5, hidden: tuple = (32, 32), dropout: float = 0.1):
        super().__init__()
        layers: list[nn.Module] = []
        prev = in_dim
        for h in hidden:
            layers.append(nn.Linear(prev, h))
            layers.append(nn.ReLU())
            if dropout > 0:
                layers.append(nn.Dropout(dropout))
            prev = h
        layers.append(nn.Linear(prev, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x).squeeze(-1)

    def predict_proba(self, X: np.ndarray, mean=None, std=None) -> np.ndarray:
        """Return P(integer_g = 1). Inputs are standardised internally if mean/std given."""
        device = next(self.parameters()).device
        Xn = X.astype(np.float32)
        if mean is not None and std is not None:
            Xn = (Xn - mean) / np.where(std > 0, std, 1.0)
        with torch.no_grad():
            logits = self(torch.from_numpy(Xn).to(device))
            return torch.sigmoid(logits).cpu().numpy()


def train_classifier(
    X: np.ndarray,
    y: np.ndarray,
    config: Optional[TrainConfig] = None,
    save_path: Optional[Path] = None,
) -> tuple[Classifier, TrainResult]:
    """Fit a classifier on (X, y). Returns (model, result)."""
    config = config or TrainConfig()
    rng = np.random.default_rng(config.seed)
    torch.manual_seed(config.seed)

    # 70/15/15 stratified split
    X_tv, X_test, y_tv, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=config.seed,
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_tv, y_tv, test_size=0.15 / 0.85, stratify=y_tv, random_state=config.seed,
    )

    # standardise on training stats
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0)
    std = np.where(std > 0, std, 1.0)
    X_train_n = (X_train - mean) / std
    X_val_n = (X_val - mean) / std
    X_test_n = (X_test - mean) / std

    # pos_weight defaults to (#neg / #pos) on training data
    pos_weight = config.pos_weight
    if pos_weight is None:
        n_pos = max(int(y_train.sum()), 1)
        n_neg = max(int(len(y_train) - n_pos), 1)
        pos_weight = float(n_neg) / float(n_pos)

    device = _device()
    model = Classifier(in_dim=X.shape[1], hidden=config.hidden, dropout=config.dropout).to(device)
    optimiser = torch.optim.Adam(model.parameters(), lr=config.lr,
                                 weight_decay=config.weight_decay)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_weight, device=device))

    Xt = torch.from_numpy(X_train_n.astype(np.float32)).to(device)
    yt = torch.from_numpy(y_train.astype(np.float32)).to(device)
    Xv = torch.from_numpy(X_val_n.astype(np.float32)).to(device)
    yv_np = y_val.astype(np.int64)

    n_train = Xt.shape[0]
    best_val_auc = -np.inf
    best_state = None
    best_epoch = -1
    no_improve = 0
    history: list[dict] = []

    for epoch in range(config.max_epochs):
        model.train()
        perm = torch.randperm(n_train, device=device)
        epoch_loss = 0.0
        for s in range(0, n_train, config.batch_size):
            idx = perm[s : s + config.batch_size]
            xb, yb = Xt[idx], yt[idx]
            optimiser.zero_grad()
            logits = model(xb)
            loss = loss_fn(logits, yb)
            loss.backward()
            optimiser.step()
            epoch_loss += loss.item() * xb.shape[0]
        train_loss = epoch_loss / n_train

        # val
        model.eval()
        with torch.no_grad():
            val_logits = model(Xv)
            val_loss = loss_fn(val_logits, torch.from_numpy(y_val.astype(np.float32)).to(device)).item()
            val_proba = torch.sigmoid(val_logits).cpu().numpy()
        try:
            val_auc = float(roc_auc_score(yv_np, val_proba))
        except ValueError:
            val_auc = float("nan")
        val_pred = (val_proba > 0.5).astype(int)
        val_acc = float(accuracy_score(yv_np, val_pred))

        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_loss,
            "val_acc": val_acc,
            "val_auc": val_auc,
        })

        if val_auc > best_val_auc:
            best_val_auc = val_auc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            best_epoch = epoch
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= config.patience:
                break

    if best_state is not None:
        model.load_state_dict(best_state)

    # test report
    model.eval()
    Xte = torch.from_numpy(X_test_n.astype(np.float32)).to(device)
    with torch.no_grad():
        test_proba = torch.sigmoid(model(Xte)).cpu().numpy()
    yhat = (test_proba > 0.5).astype(int)
    test_metrics = {
        "n_test": int(len(y_test)),
        "n_train": int(len(y_train)),
        "n_val": int(len(y_val)),
        "test_accuracy": float(accuracy_score(y_test, yhat)),
        "test_auc": float(roc_auc_score(y_test, test_proba))
                    if len(set(y_test)) > 1 else float("nan"),
        "test_precision_pos": float(precision_score(y_test, yhat, zero_division=0)),
        "test_recall_pos": float(recall_score(y_test, yhat, zero_division=0)),
        "best_val_auc": best_val_auc,
        "best_epoch": best_epoch,
        "pos_weight_used": pos_weight,
    }

    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save({
            "state_dict": model.state_dict(),
            "feature_mean": mean,
            "feature_std": std,
            "config": config.__dict__,
            "test_metrics": test_metrics,
        }, save_path)

    return model, TrainResult(
        test_metrics=test_metrics,
        val_history=history,
        feature_mean=mean,
        feature_std=std,
        best_epoch=best_epoch,
    )

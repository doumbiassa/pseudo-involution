"""Tests for psinv.theorems (Phase 1 of automatic theorem generation)."""
import sympy as sp

from psinv.theorems.cluster_detector import detect_one_param_clusters
from psinv.theorems.conjecture_generator import build_symbolic_family
from psinv.theorems.verifier import verify_family


def _disc(params, leftmost):
    return {"first_witness_params": params, "leftmost_g": list(leftmost)}


def test_cluster_detector_finds_single_axis_variation():
    discs = [
        _disc({"b_2": -1, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1, 1]),
        _disc({"b_2":  0, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1, 1]),
        _disc({"b_2":  1, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1, 1]),
    ]
    clusters = detect_one_param_clusters(discs, min_size=3)
    assert clusters, "expected at least one cluster"
    c = clusters[0]
    assert c["varying_axis"] == "b_2"
    assert c["distinct_a_values"] == 3
    assert {m[0] for m in c["members"]} == {-1, 0, 1}


def test_cluster_detector_ignores_short_clusters():
    discs = [
        _disc({"b_2": -1, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1]),
        _disc({"b_2":  0, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1]),
    ]
    assert detect_one_param_clusters(discs, min_size=3) == []


def test_cluster_detector_skips_non_dict_params():
    discs = [
        _disc(None, [1]),
        _disc([0, 0, 0, 2, 2], [1]),
        _disc({"b_2": 0, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1]),
        _disc({"b_2": 1, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1]),
        _disc({"b_2": 2, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, [1]),
    ]
    clusters = detect_one_param_clusters(discs, min_size=3)
    assert len(clusters) == 1
    assert clusters[0]["varying_axis"] == "b_2"


def test_build_symbolic_family_yields_polynomial_in_a():
    cluster = {
        "varying_axis": "b_2",
        "fixed_params": {"b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0},
        "members": [],
        "distinct_a_values": 3,
        "size": 3,
    }
    fam = build_symbolic_family(cluster, N=6)
    assert fam["construction_ok"]
    z = sp.Symbol("z")
    a = fam["a"]
    # f(a, z) must start z + a z^2 + ... (since b_2 = a)
    assert sp.simplify(fam["f"].coeff(z, 1) - 1) == 0
    assert sp.simplify(fam["f"].coeff(z, 2) - a) == 0


def test_symbolic_family_specialises_to_integer_recursion():
    # Cross-check: build the symbolic family with b_2 = a, then specialise
    # to a = 2 and compare against the leftmost column produced by the
    # non-symbolic recursion at b_2 = 2.
    from psinv.representation.free_params import phi_from_even_params, f_from_phi
    from psinv.representation.g_recovery import g_from_f_via_c

    N = 8
    z = sp.Symbol("z")
    phi_int = phi_from_even_params({2: 2, 4: 0}, N)
    f_int = f_from_phi(phi_int)
    g_int = g_from_f_via_c(f_int, N, odd_c_values=(1, 0, 0))
    expected = [int(g_int.coeff(z, k)) for k in range(N + 1)]

    cluster = {
        "varying_axis": "b_2",
        "fixed_params": {"b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0},
        "members": [(2, _disc(
            {"b_2": 2, "b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0}, expected
        ))],
        "distinct_a_values": 1,
        "size": 1,
    }
    fam = build_symbolic_family(cluster, N=N)
    rep = verify_family(fam, cluster["members"], symbolic_order=N)
    assert rep["verified"]


def test_symbolic_family_is_pseudo_involution_for_all_a():
    cluster = {
        "varying_axis": "b_2",
        "fixed_params": {"b_4": 0, "c_1": 1, "c_3": 0, "c_5": 0},
        "members": [],
        "distinct_a_values": 0,
        "size": 0,
    }
    fam = build_symbolic_family(cluster, N=8)
    rep = verify_family(fam, [], symbolic_order=8)
    # No witnesses, so witness_check.all_match is False, but the
    # symbolic identity must still hold for every a.
    assert rep["symbolic_check"]["is_pseudo_involution"]

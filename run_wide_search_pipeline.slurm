#!/bin/bash
#SBATCH -J psinv-wide-pipeline
#SBATCH -o logs/wide-pipeline-%j.out
#SBATCH -e logs/wide-pipeline-%j.err
#SBATCH -p gh
#SBATCH -N 1
#SBATCH --exclusive
#SBATCH -t 12:00:00
#SBATCH -A TRA25001

# Chained pipeline: wide search -> minimal-polynomial closure -> Riordan closure.
# Each stage parallelises over all 144 cores of one Vista node.

set -euo pipefail

module load gcc/14.2.0
module load python3/3.11.8
source $WORK/envs/psinv/bin/activate

cd $WORK/pseudo-involution-discovery

echo "=========================================="
echo " Stage 1: exp_029 wide search (11^5)"
echo "=========================================="
python -u experiments/exp_029_wide_search/run.py

echo
echo "=========================================="
echo " Stage 2: exp_030 minimal-polynomial closure"
echo "=========================================="
python -u experiments/exp_030_min_poly_closure/run.py

echo
echo "=========================================="
echo " Stage 3: exp_031 Riordan-group closure"
echo "=========================================="
python -u experiments/exp_031_riordan_closure/run.py

echo
echo "Pipeline complete."

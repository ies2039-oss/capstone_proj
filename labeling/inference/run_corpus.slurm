#!/bin/bash
#SBATCH --job-name=qwen-corpus
#SBATCH --account=torch_pr_932_general
#SBATCH --array=4
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=47:00:00
#SBATCH --output=qwen-corpus-%A_%a.log

set -euo pipefail
: "${SCRATCH:?SCRATCH must be set}"
cd "$SLURM_SUBMIT_DIR"
source "$SCRATCH/capstone/venv/bin/activate"
export HF_HOME="$SCRATCH/capstone/cache/huggingface"
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

CORPUS_RUNNER="${CORPUS_RUNNER:-run_corpus.py}"
srun python -u "labeling/inference/$CORPUS_RUNNER" \
  --model "$SCRATCH/capstone/models/Qwen3-14B" \
  --shards dataset/labeling/corpus/shards \
  --output "$SCRATCH/capstone/results/qwen14b-corpus-v6" \
  --shard "$SLURM_ARRAY_TASK_ID" --batch-size 8

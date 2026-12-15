#!/bin/bash
#SBATCH --job-name=qwen-score-full
#SBATCH --account=torch_pr_932_general
#SBATCH --array=0-59%16
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=23:00:00
#SBATCH --output=qwen-score-full-%A_%a.log
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source "$SCRATCH/capstone/venv/bin/activate"
export HF_HOME="$SCRATCH/capstone/cache/huggingface"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
printf -v shard '%03d' "$SLURM_ARRAY_TASK_ID"
srun python -u labeling/inference/run_scoring_full.py \
  --model "$SCRATCH/capstone/models/Qwen3-14B" \
  --input "dataset/scoring/full-v1/shards/$shard.jsonl" \
  --output "$SCRATCH/capstone/results/qwen14b-scoring-full-v1/shards/$shard" \
  --prompt dataset/scoring/full-v1/prompt.md --batch-size 8

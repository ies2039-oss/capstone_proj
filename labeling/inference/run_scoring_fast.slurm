#!/bin/bash
#SBATCH --job-name=qwen-score-fast
#SBATCH --account=torch_pr_932_general
#SBATCH --qos=gpu48
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=qwen-score-fast-%A_%a.log
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source "$SCRATCH/capstone/venv/bin/activate"
export HF_HOME="$SCRATCH/capstone/cache/huggingface"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
printf -v shard '%03d' "$SLURM_ARRAY_TASK_ID"
srun python -u labeling/inference/run_scoring_fast.py \
  --model "$SCRATCH/capstone/models/Qwen3-14B" \
  --input "dataset/scoring/full-v2/shards/$shard.jsonl" \
  --output "$SCRATCH/capstone/results/qwen14b-scoring-full-v2/shards/$shard" \
  --prompt dataset/scoring/full-v2/prompt.md \
  --batch-size 8 --max-new-tokens 256

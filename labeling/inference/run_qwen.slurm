#!/bin/bash
#SBATCH --job-name=qwen-pilot
#SBATCH --account=torch_pr_932_general
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=qwen-pilot-%j.log

set -euo pipefail
: "${SCRATCH:?SCRATCH must be set}"
# Submit from the project root. Activate the environment created on Torch.
cd "${SLURM_SUBMIT_DIR}"
source "$SCRATCH/capstone/venv/bin/activate"
export HF_HOME="$SCRATCH/capstone/cache/huggingface"
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

nvidia-smi --query-gpu=name,memory.total --format=csv
srun python -u labeling/inference/run_qwen.py \
  --model "$SCRATCH/capstone/models/Qwen3-14B" \
  --input dataset/labeling/validation/llm_inputs.jsonl \
  --output "$SCRATCH/capstone/results/qwen14b-validation-v6" \
  --limit 400

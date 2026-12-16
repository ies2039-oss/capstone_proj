# Qwen inference

These are project execution notes, including historical NYU-specific commands.
For a pipeline overview, start with [Methods](../../docs/METHODS.md). Outside NYU,
obtain your own authorized data and adapt scheduler paths/accounts before running
these examples. The public dashboard requires none of this setup.

- `run_qwen.py` / `.slurm`: original sequential pilot runner.
- `benchmark_qwen.py` / `.slurm`: batched validation benchmark.
- `prepare_corpus_shards.py`: create the 64 corpus input shards.
- `run_corpus.py` / `.slurm`: resumable corpus labeling.

Run commands from the project root. Guides and the current prompt stay in
`labeling/`; samples and results stay in `dataset/labeling/`.

## Policy and expression scoring

[scoring_prompt.md](scoring_prompt.md) implements the separate
[scoring codebook](../scoring_codebook.md), version `scoring-v1-draft`.
It scores policy position and respectful/hostile expression from -3 to +3,
with target groups and one short reason per axis: five model-output fields.
`run_scoring.py` runs the separate scoring task and validates its five fields.
The version suffix is historical and remains unchanged in prompts so completed
runs can be reproduced. The examples are illustrative anchors, not an independent
human-validation set.

The full-corpus fast prompt is [the frozen full-v2 prompt](../../dataset/scoring/full-v2/prompt.md),
which returns only policy_score, expression_score, and target_groups. The earlier
pilot prompt below requests reasons as well; these output schemas are different.
See [methods and version history](../../docs/METHODS.md#validation-and-interpretation).

## Run the 100-record scoring pilot

The sample in `dataset/scoring/pilot-v1/` was drawn uniformly without replacement
from all 600,442 kept records, with seed 20261205. There are no strata or content
exclusions, including no deliberate exclusion of reference examples. The saved
`sampling_manifest.json` records the seed, source checksum, row indices, and IDs.
`sample.parquet` preserves the source rows. `llm_inputs.jsonl` contains the text
and context for inference; old model labels and reasons are not sent to Qwen.

The sample was created locally with:

```bash
.venv/bin/python labeling/inference/sample_scoring.py
```

The sampler refuses to overwrite an existing sample directory. To deliberately
create another sample, specify a new `--output` directory and `--seed`.

From the Mac project root, upload the scoring files and the sample:

```bash
rsync -av --relative labeling/inference/sample_scoring.py \
  labeling/inference/run_scoring.py labeling/inference/run_scoring.slurm \
  labeling/inference/scoring_prompt.md labeling/scoring_codebook.md \
  dataset/scoring/pilot-v1/ \
  mr5970@login.torch.hpc.nyu.edu:/scratch/mr5970/capstone/project/
```

On Torch, using the existing environment and downloaded model:

```bash
cd /scratch/mr5970/capstone/project
sbatch labeling/inference/run_scoring.slurm
squeue -u mr5970
```

The job requests one L40S, four CPUs, 64 GB system RAM, and one hour. It uses
batch size 8, BF16, greedy generation, thinking disabled, and up to 1,024 output
tokens per record. Batches are halved on GPU memory errors. Oversized inputs are
logged without truncation. Invalid output remains an error, not a score of 0.

Replace `JOB_ID` with the submitted job number to follow its log:

```bash
tail -f qwen-scoring-JOB_ID.log
```

Results are in
`$SCRATCH/capstone/results/qwen14b-scoring-pilot-v1-JOB_ID/`:

- `predictions.jsonl`: valid scores, targets, reasons, and input-attached IDs.
- `review.csv`: all 100 inputs, supplied context, and the five scoring fields.
  Failed outputs have empty scoring fields; valid null scores have explanations.
- `errors.jsonl`: failed IDs, error messages, and raw invalid model responses.
- `summary.json`: completion counts, timing, and peak GPU memory.
- `run_manifest.json`, `prompt.md`, `codebook.md`: run provenance and snapshots.

Each submission uses a new result directory. This pilot runner does not resume
an interrupted run; successful predictions already written remain available.
Completion requires `summary.json` to report 100 successes and zero failures.

Download the result folder from your Mac, replacing `JOB_ID`:

```bash
rsync -av \
  mr5970@login.torch.hpc.nyu.edu:/scratch/mr5970/capstone/results/qwen14b-scoring-pilot-v1-JOB_ID/ \
  dataset/scoring/pilot-v1/qwen14b-scoring-JOB_ID/
```

Review `review.csv` against the codebook. This random sample is for initial model
review, not guaranteed coverage of every score. If it informs prompt revisions,
use a fresh sample for subsequent independent evaluation.

## Completed corpus run

All 64 shards produced final decisions for 1,358,038 records. The run spanned
3 days, 11 hours, and 14 minutes from first start to last finish, including
gaps between jobs, and used 502.9 GPU-hours including retries.

Reviewed decisions resolved 135 remaining failures (9 keep and 126 exclude).
The 325 uncertain decisions were then reviewed for the analysis export
(56 keep and 269 exclude, including seven manual exclusions). The final
kept dataset has 600,442 records.

## Historical rollout (version 2)

`run_corpus.py` now uses `corpus_prompt.md`, which preserves v6 criteria but
requests only labels and a reason. The input ID is attached by code using the
response position in the batch. Label validation, batch size, resume, and GPU
memory fallback remain unchanged. The shared `labeling/llm_prompt.md` is unchanged.

`run_corpus_v1.py` preserves the exact original runner for earlier shard resumes.
The Slurm script now defaults to shard 4 only. Nothing is automatically submitted.
Do not replace code on Torch while an existing job is queued or running.

From the Mac project root, transfer the updated files:

```bash
rsync -av labeling/inference/run_corpus.py labeling/inference/run_corpus_v1.py \
  labeling/inference/run_corpus.slurm labeling/inference/corpus_prompt.md \
  mr5970@login.torch.hpc.nyu.edu:/scratch/mr5970/capstone/project/labeling/inference/
```

On Torch, submit shard 4 (only if it is not already queued/running):

```bash
sbatch labeling/inference/run_corpus.slurm
```

To resume an earlier shard created with the original runner, use:

```bash
sbatch --export=ALL,CORPUS_RUNNER=run_corpus_v1.py --array=2 \
  labeling/inference/run_corpus.slurm
```

New shards use the same result root but have their own versioned provenance.
Completed shards 0–3 do not need to be rerun. After shard 4, remaining new shards:

```bash
sbatch --array=5-63%16 labeling/inference/run_corpus.slurm
```

## Original rollout instructions (version 1; historical)

Use Qwen3-14B, the frozen v6 prompt, Transformers, and batch size 8.
Start with shards 0–3 on four L40S GPUs. These results count toward the full run.

## 1. Prepare and transfer inputs

The local shards were generated with:

```bash
.venv/bin/python labeling/inference/prepare_corpus_shards.py
```

This creates 64 fixed shards under `dataset/labeling/corpus/shards/`.
Records are distributed by row index modulo 64, mixing posts and comments.
The shard manifest records counts and checksums. Keep this folder unchanged.
Do not regenerate or overwrite it during a run.

From the Mac project root:

```bash
rsync -av --relative labeling/inference/ labeling/llm_prompt.md \
  labeling/inclusion_rule.md \
  mr5970@login.torch.hpc.nyu.edu:/scratch/mr5970/capstone/project/

rsync -av --relative dataset/labeling/corpus/shards/ \
  mr5970@login.torch.hpc.nyu.edu:/scratch/mr5970/capstone/project/
```

Only the compact input shards are needed on Torch, not the full prepared dataset.

## 2. Submit the first four shards

On Torch:

```bash
cd /scratch/mr5970/capstone/project
source "$SCRATCH/capstone/venv/bin/activate"
python -m pip install pyarrow
sbatch labeling/inference/run_corpus.slurm
```

Each task requests one L40S, four CPUs, 64 GB RAM, and 47 hours.
The default array runs only shards 0–3; it does not automatically start the rest.
The four shards contain 84,880 records. At the benchmark rate, allow about
7.7 hours of execution, plus loading and queue time; actual lengths affect speed.

```bash
squeue -u mr5970
# Replace ARRAY_JOB_ID with the submitted job ID; 0 is the shard number.
tail -f qwen-corpus-ARRAY_JOB_ID_0.log
```

## 3. Resume or continue

Results live under `$SCRATCH/capstone/results/qwen14b-corpus-v6/shard-XX/`.
Each completed batch is flushed to disk. A restart skips saved successful IDs;
failed or unfinished records are retried. Errors are never treated as exclusions.
A partially written final prediction line is discarded on restart.
The same shard cannot be processed concurrently by two jobs.

To resume shard 2 after its previous job stops:

```bash
sbatch --array=2 labeling/inference/run_corpus.slurm
```

When satisfied with the initial run, submit the remaining 60 shards:

```bash
sbatch --array=4-63%16 labeling/inference/run_corpus.slurm
```

This caps the new array at 16 concurrent GPUs; any still-running initial tasks
also count toward the user quota. Existing successful records are not repeated.

## 4. Completion and limitations

A shard is complete only when `summary.json` says `status: complete` and the
successful total equals its input rows. Prediction JSONL is the progress record
if a job ends before writing its summary. Historical errors stay in the error log
on resume; they may have been resolved by later successful predictions.

The runner halves batches on GPU memory errors. A single record that still fails,
invalid JSON, or an oversized input remains an explicit error for review/retry.
No text is silently truncated. Keep code, prompt, package versions, and model
unchanged when resuming; the runner rejects changed provenance. Sampling can
vary when unfinished records are regrouped after a restart or memory error.

Do not edit the v6 prompt during this run. Before analysis, reconcile all 64
outputs against the shard manifest, including unique IDs, counts, and unresolved
errors. Keep the final labels joined to prepared records by `record_id`.

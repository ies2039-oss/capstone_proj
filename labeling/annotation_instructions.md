# Pilot annotation

Annotator names: `ivy`, `leo`, `howard`, and `minnie`.

## 1. Start with development

- Read [inclusion_rule.md](inclusion_rule.md).
- Open your file: `dataset/labeling/development/human/annotator_NAME.csv`.
- In Excel, import the CSV using UTF-8 encoding.
- Each person has 40 development records: 20 unique and 20 shared.
- Label independently before discussing disagreements.
- Do not look at LLM predictions before labeling.

## 2. Fill three columns

- `topic_label`: `relevant`, `irrelevant`, or `uncertain`.
- `us_label`: `US`, `mixed`, `other`, or `unclear`.
- `reason`: one short explanation based on the text and geographic evidence.
- Keep record IDs and text unchanged.
- Preserve independent labels; save resolved judgments separately.
- Code will derive the final keep/exclude/uncertain decision.

## 3. Judge the target text

- For posts, judge the title and body.
- For comments, judge the comment; use supplied post context to clarify meaning.
- A relevant post does not make every comment relevant.
- Missing context alone does not imply uncertainty.
- Text is supplied without truncation or translation.

## 4. Move to validation after finalizing the prompt

- Use development disagreements and LLM comparisons to finalize the guide and prompt.
- Then open `dataset/labeling/validation/human/annotator_NAME.csv`.
- Each person has 100 validation records, assigned to one annotator each.
- Label independently, without seeing model predictions.
- Do not use validation text, labels, or results to refine the prompt.

## LLM files and comparison

- Each split has an `llm_inputs.jsonl` file containing the same target text and context as the human CSVs.
- Follow the inclusion guide; the runner sends only the concise [llm_prompt.md](llm_prompt.md).
- Development V1–V5 and 400-record V5–V6 runs are complete. The current prompt is V6.
- Save model outputs separately from human labels.
- Compare criterion labels and derived decisions, rather than treating reasons as categorical labels.

## Sampling files

- `sample.parquet`: selected prepared records, saved within each split.
- sample_membership.csv (local-only research file: `dataset/labeling/development/sample_membership.csv`): split membership, post groups, and validation inclusion probabilities.
- assignments.csv (local-only research file: `dataset/labeling/development/assignments.csv`): annotator assignments and shared-record flags.
- [sampling_manifest.json](../dataset/labeling/development/sampling_manifest.json): sampling settings and source provenance.
- Validation has equal numbers of posts and comments; weight combined estimates by prepared corpus counts.
- The enriched development sample cannot estimate corpus relevance rates.

## Model and Torch setup

- Model: `Qwen/Qwen3-14B`, with thinking disabled (`enable_thinking=False`).
- Start with one L40S GPU; tune context length and batch size to fit its memory.
- Create a Python environment and install inference dependencies on Torch.
- Download the model once. Store model files and caches under `$SCRATCH/capstone/`.
- `$SCRATCH` points to your personal HPC scratch directory; `echo "$SCRATCH"` shows its path.
- Scratch is temporary and unbacked; copy important results to durable storage.
- Transfer the inclusion guide, prompt, and development JSONL to Torch.
- Prepare a resumable runner and Slurm script using account `torch_pr_932_general`.
- Request a one-hour GPU job for the first development run; queue time is separate.
- Save labels, errors, model revision, prompt, generation settings, and runtime.
- Compare the 100 development predictions with independent human labels and refine the prompt.
- Freeze the guide, prompt, and settings before running the 400 validation records.
- Use measured throughput and validation quality to decide whether to label the full corpus.
- Full-corpus inputs come from prepared Parquet parts; save labels by `record_id` under `dataset/labeled/`.
- The runner and Torch environment have been used successfully on one L40S.
- Review corrections are saved in V3 human review (local-only research file: `dataset/labeling/development/qwen14b-development-v3/human_review.md`); original annotations are preserved.

## Current combined filter and review

- `political_label` is political/non-political; political content does not require a stance.
- Final keep requires topic relevant, geography US/mixed, and political content political.
- Non-political records are excluded from the analysis, even when topic-relevant.
- `relevance_decision` preserves topic/geography-only eligibility.
- V6 review and group decisions: review summary (local-only research file: `dataset/labeling/validation/qwen14b-validation-v6/review_summary.md`).
- The working count is 32/400 errors (8%); 13 borderline cases remain unresolved.
- The 400-record sample informed V6, so it is no longer an untouched test set.

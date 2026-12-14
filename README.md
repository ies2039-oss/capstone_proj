# US immigrant labor research

Explore Reddit discussion of immigrant labor in a US context.
**Start with the [research plan](plan.md).**

## Live dashboard

[Open the interactive dashboard](https://ies2039-oss.github.io/capstone_proj/).
It covers **600,442 scored records** from 2015–2025: **27,988 posts** and
**572,454 comments**. Select posts, comments, or both for the quarterly trends
and polarization metrics.

The site updates when the generated dashboard is pushed to `main`.
See [dashboard source and publishing instructions](EDA/README.md).

## Project navigation

| Task | File |
| --- | --- |
| Follow the filtering and evaluation pipeline | [Research plan](plan.md) |
| Understand relevance labels | [Inclusion rules](labeling/inclusion_rule.md) |
| Inspect and prepare records with post context | [Preparation notebook](preparation/prepare_dataset.ipynb) |
| Understand the extraction query and limitations | [October 17 search notes](dataset/raw/international_labor_usa_search_notes_2026-10-17.md) |
| Read initial posts/comments findings | [EDA report](dataset/initial_eda/review.md) |
| Inspect numerical summaries | [EDA summary](dataset/initial_eda/summary.json) |
| Regenerate numerical summaries | [EDA script](dataset/initial_eda.py) |
| Review V3 development corrections | [Human review](dataset/labeling/development/qwen14b-development-v3/human_review.md) |
| Run corpus labeling | [Inference instructions](labeling/inference/README.md) |
| Compare human and model labels | [Evaluation notebook](labeling/evaluate_labels.ipynb) |
| Define policy and expression scores | [Scoring codebook (draft)](labeling/scoring_codebook.md) |
| Review real scoring examples | [Codebook examples](labeling/scoring_codebook.md#6-real-examples-one-per-score-per-axis) |
| Prepare Qwen scoring instructions | [Scoring prompt (draft)](labeling/inference/scoring_prompt.md) |
| Configure the archive MCP connection | [Setup instructions](dataset/README.md) |

## Original research exports

The October 17 original exports and their documentation are in **`dataset/raw/`**:

- [Posts CSV.GZ](dataset/raw/international_labor_usa_posts_2000-01-01_2026-10-17.csv.gz): 109,833 records.
- [Comments CSV.GZ](dataset/raw/international_labor_usa_comments_2000-01-01_2026-10-17.csv.gz): 1,550,118 records; stored with Git LFS.
- [Keyword inventory CSV.GZ](dataset/raw/international_labor_usa_keywords_2026-10-17.csv.gz): 88 keyword-group pairs.
- [Extraction manifest](dataset/raw/international_labor_usa_manifest_2026-10-17.json): query, dates, counts, and checksums.
- [Compression manifest](dataset/raw/international_labor_usa_compressed_files_2026-10-17.json): compression sizes and verification metadata.

These are **keyword-selected candidates**, not relevance-validated records or
complete threads. Matching data ends August 31, 2026, despite the requested
October 17 endpoint. Exclusions and labels are applied to derived records.

## Prepared candidate dataset

`dataset/prepared/` contains Parquet parts for **2015–2025 inclusive (UTC)**,
excluding all posts and comments from `r/halo` and `r/UKPersonalFinance`.

| Record type | Raw input | Date excluded | Subreddit excluded | Prepared rows |
| --- | ---: | ---: | ---: | ---: |
| Posts | 109,833 | 19,895 | 2,187 | 87,751 |
| Comments | 1,550,118 | 244,208 | 35,623 | 1,270,287 |
| Total | 1,659,951 | 264,103 | 37,810 | 1,358,038 |

Date exclusions are applied first; subreddit counts cover only the retained date
window, so exclusions do not overlap. These **1,358,038 records are candidates,
not relevance-labeled data**. Comments without matching post context are retained.
Raw exports remain unchanged.

## Final analysis dataset

Corpus labeling covered **1,358,038 prepared records**. The analysis subset
contains **600,442 kept records** in `dataset/labeling/FINAL/kept.parquet`.
The `all_candidates` export contains **600,711 records initially marked keep or
uncertain**, including 269 excluded during review. Both exports are available
locally in CSV and Parquet.

## Folder roles

- **`dataset/`:** MCP setup and EDA.
- **`EDA/`:** Current dashboard, earlier snapshots, aggregate metrics, and publishing scripts.
- **`dataset/raw/`:** Original compressed CSV exports, manifests, and extraction notes.
- **`dataset/initial_eda/`:** Written report and generated numerical summary.
- **`dataset/prepared/`:** Prepared candidate Parquet parts, preparation manifest, and inspection report.
- **`preparation/`:** Full-corpus preparation notebooks.
- **`labeling/`:** Guide, prompt, annotation instructions, sampling/evaluation notebooks, and an `inference/` folder for Qwen runners.
- **`dataset/labeling/`:** Pilot samples, human annotations, assignments, and versioned model results.
- **Local configuration:** `.codex/`, `.cursor/`, `.mcp.json`, and `.csmap-key`
  support local archive access. Credentials must remain private.

**The initial EDA covered all 109,833 posts and 1,550,118 comments**, reading both
`.csv.gz` exports with Conda Python to handle NUL characters in comments. Rerunning `initial_eda.py` updates **only `summary.json`**;
the written `review.md` was updated separately from those results. The preparation
notebook reads compressed raw inputs, keeps 2015–2025 UTC, excludes the two agreed communities,
and writes labeling-ready Parquet records to `dataset/prepared/`.

## Labeling file structure

```text
preparation/
  data_inspection.ipynb       # Original inspection notebook
  prepare_dataset.ipynb       # Date/community filtering and context preparation
labeling/
  inclusion_rule.md
  annotation_instructions.md
  sample_pilot.ipynb
  evaluate_labels.ipynb
  llm_prompt.md               # Current execution prompt
  inference/                 # Python runners, Slurm scripts, run instructions
    README.md
    run_qwen.py
    run_qwen.slurm
    benchmark_qwen.py
    benchmark_qwen.slurm
    prepare_corpus_shards.py
    run_corpus.py
    run_corpus.slurm
dataset/
  raw/                       # Original exports, manifests, extraction notes
  prepared/                  # Local generated Parquet parts and preparation reports
  labeling/
    development/
      sampling_manifest.json
      sample_membership.csv
      assignments.csv
      sample.parquet
      llm_inputs.jsonl
      human/                 # Independent annotator files
      human_model_disagreements.csv
      qwen14b-development-v1/
      qwen14b-development-v2/
      qwen14b-development-v4/
      qwen14b-development-v5/
      qwen14b-development-v3/
        predictions.jsonl
        run_manifest.json
        prompt.md            # Prompt snapshot used for this run
        guide.md             # Guide snapshot for provenance
        summary.json
        errors.jsonl
        human_review.md      # Corrections and discussion after comparison
    validation/              # Original 400-record sample; later used for V6 refinement
      sample.parquet
      llm_inputs.jsonl
      human/
      qwen14b-validation-v5/
      qwen14b-validation-v6/   # Predictions, full review CSV, and review summary
  initial_eda/
  initial_eda.py
  README.md
```

The runner sends the concise prompt; the guide remains the topic/geography policy
source. Development runs V1–V5 and 400-record runs V5–V6 are complete. The binary
`political_label` distinguishes political content from individual procedural advice;
it does not measure stance. `filter_decision` requires relevant + US/mixed + political.
`relevance_decision` retains the topic/geography-only result.

The V6 working review count is **32 errors out of 400 (8%)**, with **13 borderline
cases unresolved** and one acceptable either way. This is not an independent
held-out accuracy estimate: the sample informed prompt revisions. Details and group
decisions are in [V6 review](dataset/labeling/validation/qwen14b-validation-v6/review_summary.md).
Original predictions and human annotations remain separate from review judgments.
Full-corpus labels will later go under `dataset/labeled/`.

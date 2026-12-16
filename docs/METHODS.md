# Methods and project guide

This project asks how policy preferences and interpersonal expression in
U.S. immigrant-labor discourse on Reddit changed from 2015 to 2025. It is an
observational study of a selected corpus, not an estimate of all Reddit opinion
or a causal evaluation of presidential administrations.

## Reading the results

Start with the [interactive dashboard](https://ies2039-oss.github.io/capstone_proj/).
Policy X describes restrictive versus open employment access. Expression Y
describes respect versus hostility toward people or groups. These are separate
ordinal dimensions: a restrictive policy preference does not itself imply
hostility. Zero indicates no qualifying direction or expression; null indicates
an unscorable axis under the rubric.

## Pipeline

| Stage | What it does | Code or documentation |
| --- | --- | --- |
| Source selection | Query archived posts and comments for immigrant-labor topics and U.S. context | [Extraction notes](../dataset/raw/international_labor_usa_search_notes_2026-10-17.md) |
| Preparation | Deduplicate, restrict dates, apply documented community exclusions, and attach original-post context when available | [Preparation notebook](../preparation/prepare_dataset.ipynb) |
| Relevance labeling | Keep records satisfying topic, U.S./mixed geography, and political-content criteria | [Execution rubric](../labeling/inference/corpus_prompt.md) and [human instructions](../labeling/annotation_instructions.md) |
| Scoring | Assign independent X/Y scores and expression targets | [Codebook](../labeling/scoring_codebook.md) and [inference documentation](../labeling/inference/README.md#policy-and-expression-scoring) |
| Analysis | Compute distributions, temporal summaries, and administration comparisons | [Dashboard builder](../EDA/build_eda_dec11.py) and [analysis documentation](../EDA/README.md) |

The prepared candidate corpus contains 1,358,038 records. Relevance filtering and
review retained 600,442 records: 27,988 posts and 572,454 comments. Detailed query
coverage, counts, exclusions, and checksums belong to the extraction notes and
run manifests rather than the repository landing page.

Political content includes substantive policy reporting and institutional
criticism without requiring a partisan statement or an expressed stance.
Practical visa procedures alone can be topic-relevant but excluded by the final
political-content criterion. The older [topic/geography guide](../labeling/inclusion_rule.md)
describes the earlier, narrower filtering task; use the execution rubric for the
final three-criterion filter.

## Validation and interpretation

Development examples and human review informed prompt revisions. The 400-record
relevance reference set was used during refinement, so its agreement figures
are not an untouched held-out accuracy estimate. Scoring audits and the
second-pass zero experiment address different questions: repeated prompting
checks stability, while human judgments assess label validity.

The score version identifier `scoring-v1-draft` was retained in saved prompts and
run manifests. It identifies the rubric used in the completed study; it does not
mean that scoring is still pending or that the labels have been fully validated.
Historical prompt snapshots retain their original bytes and version identifiers.

Marginal percentages exclude nulls on the active axis. The administration
nonzero view requires both axes nonzero; it therefore describes a smaller,
conditional population. Sarle’s b describes distribution shape and is sensitive
to skew and zeros. Wasserstein distances compare normalized joint distributions
under the stated ordinal-grid cost. See the dashboard for sample sizes and the
underlying distributions.

## Reproducing the work outside NYU

Viewing the saved dashboard and inspecting aggregate results require no archive
credentials. Regenerating analysis from records requires authorized local data;
see [data access](DATA_ACCESS.md). Repository visibility is not an access grant.

The original inference jobs used NYU Torch, cloud resources, and NYU Langone
UltraViolet. The SLURM files contain project-specific paths, accounts, GPU
requests, and environment names. Adapt them to your own scheduler and environment;
they are historical execution examples, not universal setup commands. A GPU is
needed for model inference, not for viewing the dashboard or packaging Pages.

The dashboard builder also contains a local interpreter path for SciPy-based
calculations. The [dashboard README](../EDA/README.md) identifies this dependency
and distinguishes full regeneration from packaging the saved HTML.

## Repository layout

- `EDA/`: dashboard, aggregate statistics, figure exports, and build/publishing code.
- `labeling/`: relevance/scoring definitions, preparation of inference inputs, and runners.
- `preparation/`: notebooks for preparing the candidate corpus.
- `dataset/`: archive-access utilities, provenance, and local research-data paths.
- `docs/`: methods and data-sharing documentation for readers outside the project.

The original [research plan](../plan.md) records design decisions and historical
workflow details. It is not the current execution status.

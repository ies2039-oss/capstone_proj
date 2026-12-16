# Relevance filtering plan

**Historical planning document.** For the completed pipeline and current status,
see [Methods and project guide](docs/METHODS.md) and the
[live dashboard](https://ies2039-oss.github.io/capstone_proj/).

Use **one prompted LLM** for relevance filtering, check it against a small
**human-labeled pilot**, then apply it to the prepared candidate corpus. Keep this
a practical data-preparation step rather than a model-comparison project. This document plans future
work; it does not indicate that sampling, exclusions, or labeling are complete.

## 1. Define the stage-one candidate corpus

Use the October 17 posts, comments, keyword inventory, extraction notes, and
manifests in `dataset/raw/`. The Boolean keyword query is the initial filter;
no NLP relevance model is documented in that extraction.

- **Preserve raw exports unchanged.**
- **Restrict derived candidates to 2015–2025 inclusive**, using UTC creation dates
  (`2015-01-01 <= created_at < 2026-01-01`).
- **Exclude `r/halo` and `r/UKPersonalFinance` before pilot sampling** in a derived
  dataset. Record excluded post/comment counts and the reasons: H2A/Halo 2
  Anniversary and H2B/Help to Buy keyword ambiguities, respectively.
- Other exclusions, including AskReddit, remain undecided.
  Document community exclusions separately from content-labeling rules.
- Retain news/worldnews and visa-help communities as candidates subject to the
  same substantive relevance criteria.

Posts and comments were searched independently; these are not complete threads.
Requested dates are January 1, 2000–October 17, 2026 UTC, but matching records end
August 31, 2026. This does not establish complete archive coverage. Stage-two
evaluation cannot measure relevant records missed by the query or exclusions.

**Output:** Candidate-corpus definition; exclusion rules and counts recorded in
`dataset/prepared/preparation_manifest.json` during preparation.

## 2. Finalize inclusion rules

Use the **[relevance labeling guide](labeling/inclusion_rule.md)** as the
source of truth for content-labeling rules. This plan defines the workflow;
the guide defines how humans and models judge records.

- **Topic and geography labels:** See [sections 1–2](labeling/inclusion_rule.md#1-topic-relevance).
- **Keep/exclude/uncertain logic:** See [section 3](labeling/inclusion_rule.md#3-combine-the-labels).
- **Context, enforcement, missing text, and language:** See [section 4](labeling/inclusion_rule.md#4-ambiguous-cases-and-context).
- **Worked examples:** See [section 5](labeling/inclusion_rule.md#5-worked-examples).

Guide checklist:

- [x] Explicitly cover entry into US employment and subsequent employment experiences.
- [x] State that student admissions, tuition, and student life alone do not qualify.
- [x] Emphasize substantive employment connections for enforcement, rather than
  incidental jobs mentions.
- [ ] Add H2A/Halo and H2B/Help to Buy ambiguity examples in a new guide version;
  acronyms alone are insufficient.

Existing guide rules already cover practical visa questions, offshoring,
substantive US comparisons, and uncertainty; maintain those definitions there
rather than duplicating them here.

**Output:** A versioned guide with positive, negative, and ambiguous examples.

## 3. Exclude communities and prepare text and post context

Use [prepare_dataset.ipynb](preparation/prepare_dataset.ipynb) for a single
preparation workflow; no intermediate subreddit-filtered dataset is needed.

- Read the original **`.csv.gz` files directly in chunks** from `dataset/raw/`.
- Apply the date window first; stop on invalid dates and record date exclusions.
- Apply the section 1 community exclusions to posts and comments separately, matching
  subreddit names case-insensitively. Do not remove all H2A/H2B text matches.
- Record input, date-excluded, community-excluded, and retained counts by record
  type, plus counts by excluded community within the date window. Exclusion counts
  must not overlap. Keep records with missing subreddit values.
- Check schemas, counts, IDs, dates, missing/deleted text, and lengths against
  the manifests.
- Preserve source fields and create **separate model-input fields**.
- Keep punctuation, negation, and stopwords.
- Document language handling and any long-input truncation/chunking policy
  before labeling.

Prepare inputs according to the guide's
[labeling units](labeling/inclusion_rule.md#purpose-and-unit-of-labeling):

1. **Posts:** Use title and body.
2. **Comments:** Use their own text plus available matching post title/body.

Left-join comment `post_id` to post `id`, normalizing ID prefixes consistently.
Retain every nonexcluded comment, including missing post IDs and unmatched posts. Record whether
the post was found and whether usable text was available. Clearly separate target
text from supplied context in both human and model inputs.

Do not supply predicted post labels as a substitute for post text. Apply the
guide's [context rules](labeling/inclusion_rule.md#4-ambiguous-cases-and-context)
when labeling comments.

Current exports lack parent-comment IDs/text. Attached context is the original
post, not the immediate parent reply. Missing context must not be invented.
Quantify context coverage and preserve original post/comment fields separately.

**Output:** Compressed Parquet parts in `dataset/prepared/posts/` and
`dataset/prepared/comments/`, preserving source fields and adding stable namespaced
IDs, model-input text, post context, and context-availability/status fields.
`preparation_manifest.json` records sources, exclusions, settings, output parts,
counts, and completion status; `inspection_report.json` holds descriptive statistics.

## 4. Select development and held-out samples

Keep human labeling small and focused; sample sizes remain to be decided.

- **Development:** Use a small sample spanning posts/comments and context
  availability, with extra ambiguous ICE, OPT/CPT, H2A/H2B, and news examples.
  Use it to resolve rule ambiguities and refine the prompt.
- **Held-out test:** Reserve a separate random sample from the prepared corpus,
  stratified by posts/comments so each can be evaluated. Record inclusion
  probabilities and use weights for a combined estimate if allocation is
  disproportionate. Do not use only difficult examples to estimate performance.

- **Keep a post and its associated comments in the same split**, including when
  the post appears only as context. Group comments sharing a post ID together.
- Document handling of missing IDs, the sampling seed, frame, and allocations.
- **Reserve test membership before development**; do not use test examples to
  refine the prompt.

**Output:** Development/test samples and reproducible sampling manifests under
`dataset/labeling/`. A small CSV export may be used for manual annotation.

## 5. Human-label the pilot

- Follow the guide's [labeling and disagreement procedure](labeling/inclusion_rule.md#6-labeling-record-and-disagreement-handling),
  **without seeing model predictions**.
- Humans and models receive **the same target text and context**.
- **Double-label a shared subset** and assess agreement by criterion.
- Preserve independent and adjudicated labels, annotator IDs, guide versions,
  and context availability.

Refine the guide using development disagreements. Finalize it before final test
annotation/evaluation and apply consistent rules across sets. Keep unresolved
cases uncertain. Held-out labels must not guide prompt development.

**Output:** Independent and adjudicated human labels under `dataset/labeling/`,
kept separate from model predictions.

## 6. Configure one prompted LLM

Choose one model suitable for the available budget and runtime. No model has been
selected. Use the inclusion guide as prompt instructions; do not train a classifier
or generate embeddings in the main workflow.

- **LLM outputs:** `topic_label`, `us_label`, and a brief evidence-based `reason`.
- **Optional LLM output:** `context_needed`, indicating whether its judgment
  depends on supplied context.
- **Preparation code:** Supplies actual context availability; the LLM must not
  invent metadata.
- **Decision code:** Derives the final decision using the inclusion guide.

- Refine the prompt using **development examples only**.
- Inspect false positives, false negatives, and uncertainty.
- Save exact model versions, prompts, example selections, generation settings,
  and input-handling policies.
- Treat classified text as data, not instructions.
- Track refusals, malformed responses, and processing errors **separately from
  semantic uncertainty**.

**Self-reported confidence is not a calibrated probability.** Confidence scores
are not required deliverables.

**Output:** Saved prompt/model configuration under `labeling/` and a brief
development error review under `dataset/labeling/`.

## 7. Validate once on the untouched human-labeled test set

Evaluate topic, geography, and the combined decision. **Report posts and comments
separately**, with a sampling-weighted combined estimate where appropriate.

| Measure | Purpose |
| --- | --- |
| Keep precision | Fraction of retained records humans judge eligible |
| Relevant-record recall | Fraction of human-eligible records retained |
| Uncertain rate | Fraction requiring unresolved semantic review |
| Error review | Inspect mistakes and context dependence; subgroup findings are descriptive when samples are small |
| Operational performance | Cost, throughput, invalid responses, and failures |

- Report confusion tables, denominators, and uncertainty intervals.
- State how human-uncertain records and model abstentions are handled; **do not
  silently drop them** to inflate performance.
- Recall should expose eligible records deferred as uncertain as well as
  wrongly excluded ones.
- Small subgroups may need more data.

Set acceptable precision/recall and review-capacity targets before inspecting
final test results. Development examples support prompt refinement; the held-out
sample checks the finalized configuration. If test errors drive revisions, reserve a
fresh untouched sample for final evaluation.

**Output:** Brief validation results under `dataset/labeling/` and a decision on
full-corpus readiness. Measure a small inference batch to estimate full-run cost
and runtime before proceeding.

## 8. Classify the full candidate corpus

Completed. Qwen3-14B processed all 1,358,038 prepared records across 64 shards.
Reviewed decisions resolved 135 failed outputs. A separate review resolved the
325 uncertain decisions, including seven manual exclusions.

The final CSV and Parquet exports are in `dataset/labeling/FINAL/`.
Use `kept.parquet` (600,442 rows) for analysis and `all_candidates.parquet`
(600,711 rows) to audit the keep-or-uncertain cohort.

## 9. Audit and optional extensions

Human-review fresh samples of kept, excluded, and uncertain records. Compare
retention and uncertainty over time, across communities, and by context
availability. Investigate changes before interpreting substantive trends.
The audit describes the selected corpus, not all Reddit discussion.

If quality is inadequate, first inspect guide ambiguity, context, and prompt
errors. Embeddings, supervised classifiers, and distillation are deferred options
only if measured LLM quality or cost makes them necessary; they are not planned
deliverables. Any resulting revisions need fresh untouched validation examples.

Optional later discussion-type labels are multilabel: practical help,
policy/labor-market discussion, and personal experience, with other/unclear
available. Keep these separate from relevance filtering. Stance, sentiment,
hostility, and polarization analysis are later tasks.

## Planned deliverables

| Field/artifact | Meaning |
| --- | --- |
| Original records and `record_id` | Traceable source data with distinct post/comment IDs |
| `topic_label`, `us_label`, `reason` | Model judgments and brief supporting explanation |
| `filter_decision` | Deterministically derived keep/exclude/uncertain |
| Context fields | Supplied post title/body, join ID, availability/status; optional context dependence |
| Provenance | Guide, prompt, model, and run versions; operational status |
| Human labels and sample manifests | Sampling design, splits, independent and adjudicated labels |
| Reports | Development and v6 sample reviews, exclusions, and post-run audit |

## Current implementation status

- Prepared corpus: 1,358,038 records from 2015–2025, excluding halo and UKPersonalFinance.
- Pilot: 100 development records and an original 400-record validation sample.
- Qwen3-14B runs: development V1–V5, followed by 400-record V5 and V6 runs.
- Political eligibility is now required for final retention. Binary `political_label`
  is independent of topic/geography and does not require a stance.
- Keep requires topic relevant, geography US/mixed, and political_label political.
  Any clearly failing criterion excludes; remaining unresolved combinations are uncertain.
- Preserve topic/geography-only results as `relevance_decision`.
- V6 working review: 32/400 errors (8%), with 13 borderline cases unresolved and
  one acceptable either way. This is a reviewed-sample result, not an independent
  held-out estimate; the original validation sample informed V6 revisions.
- Review decisions: V6 summary (local-only research file: `dataset/labeling/validation/qwen14b-validation-v6/review_summary.md`).
- Full-corpus labeling, failure review, and final exports are complete.

## Next analysis steps

1. Profile the kept data by year, subreddit, record type, and thread.
2. Pilot separate measures for policy stance and hostility. Distinguish hostility
   toward political groups from hostility toward immigrants.
3. Estimate trends separately for posts and comments and within subreddits.
   Check how changes in subreddit composition affect the overall trend.

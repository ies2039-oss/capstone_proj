# Relevance filtering plan

Develop a relevance filter on a **human-labeled pilot**, evaluate it on **untouched
examples**, then apply it to the full candidate corpus. This document plans future
work; it does not indicate that sampling, exclusions, or labeling are complete.

## 1. Define the stage-one candidate corpus

Use the October 17 posts, comments, keyword inventory, extraction notes, and
manifests in `dataset/`. The Boolean keyword query is the initial filter;
no NLP relevance model is documented in that extraction.

- **Preserve raw exports unchanged.**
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

**Output:** Candidate-corpus definition and an exclusion manifest.

## 2. Finalize inclusion rules

Use the **[relevance labeling guide](small_pilot/inclusion_rule.md)** as the
source of truth for content-labeling rules. This plan defines the workflow;
the guide defines how humans and models judge records.

- **Topic and geography labels:** See [sections 1–2](small_pilot/inclusion_rule.md#1-topic-relevance).
- **Keep/exclude/uncertain logic:** See [section 3](small_pilot/inclusion_rule.md#3-combine-the-labels).
- **Context, enforcement, missing text, and language:** See [section 4](small_pilot/inclusion_rule.md#4-ambiguous-cases-and-context).
- **Worked examples:** See [section 5](small_pilot/inclusion_rule.md#5-worked-examples).

Before labeling, clarify these discussion points in a new guide version:

- Explicitly cover entry into US employment and subsequent employment experiences.
- Add H2A/Halo and H2B/Help to Buy ambiguity examples; acronyms alone are insufficient.
- State that student admissions, tuition, and student life alone do not qualify.
- Emphasize substantive employment connections for enforcement, rather than
  incidental jobs mentions.

Existing guide rules already cover practical visa questions, offshoring,
substantive US comparisons, and uncertainty; maintain those definitions there
rather than duplicating them here.

**Output:** A versioned guide with positive, negative, and ambiguous examples.

## 3. Prepare text and post context

- Read the original **`.csv.gz` files directly in chunks**.
- Check schemas, counts, IDs, dates, missing/deleted text, and lengths against
  the manifests.
- Preserve source fields and create **separate model-input fields**.
- Keep punctuation, negation, and stopwords.
- Document language handling and any long-input truncation/chunking policy
  before labeling.

Prepare inputs according to the guide's
[labeling units](small_pilot/inclusion_rule.md#purpose-and-unit-of-labeling):

1. **Posts:** Use title and body.
2. **Comments:** Use their own text plus available matching post title/body.

Left-join comment `post_id` to post `id`, normalizing ID prefixes consistently.
Retain every comment, including missing IDs and unmatched posts. Record whether
the post was found and whether usable text was available. Clearly separate target
text from supplied context in both human and model inputs.

Do not supply predicted post labels as a substitute for post text. Apply the
guide's [context rules](small_pilot/inclusion_rule.md#4-ambiguous-cases-and-context)
when labeling comments.

Current exports lack parent-comment IDs/text. Attached context is the original
post, not the immediate parent reply. Missing context must not be invented.
Quantify context coverage and preserve original post/comment fields separately.

**Output:** Prepared records with stable namespaced IDs, model-input text, post
context, and context-availability/status fields.

## 4. Select development and held-out samples

Start with **stratified random sampling, without embeddings**. Cover posts/comments,
years, community groups, keyword/topic groups, text lengths, and comments with
and without context. Define reproducible strata and handling of overlapping
keyword groups. Sample sizes remain to be decided, with enough records to
evaluate posts and comments separately.

- **Development:** Include extra ambiguous ICE, OPT/CPT, H2A/H2B, and news examples.
- **Held-out test:** Use a separate probability-based sample reflecting the candidate
  corpus. Record inclusion probabilities and apply weights if sampling strata
  disproportionately. An enriched challenge set alone cannot estimate overall
  performance.

- **Keep a post and its associated comments in the same split**, including when
  the post appears only as context. Group comments sharing a post ID together.
- Document handling of missing IDs, the sampling seed, frame, and allocations.
- **Reserve test membership before development**; do not use test examples to
  choose prompts or models.

**Output:** Reproducible development/test manifests and labeling records.

## 5. Human-label the pilot

- Follow the guide's [labeling and disagreement procedure](small_pilot/inclusion_rule.md#6-labeling-record-and-disagreement-handling),
  **without seeing model predictions**.
- Humans and models receive **the same target text and context**.
- **Double-label a shared subset** and assess agreement by criterion.
- Preserve independent and adjudicated labels, annotator IDs, guide versions,
  and context availability.

Refine the guide using development disagreements. Finalize it before final test
annotation/evaluation and apply consistent rules across sets. Keep unresolved
cases uncertain. Held-out labels must not guide prompt development.

**Output:** Human-annotated reference sets and documented adjudication.

## 6. Develop one or two LLM classifier candidates

Begin with **prompted LLM-assisted annotation**. Training a classifier or generating
embeddings is not initially required. Compare one or two models based on accuracy,
cost, hardware, and runtime. Local/open models and inexpensive APIs are options;
no particular model has been selected.

- **LLM outputs:** `topic_label`, `us_label`, and a brief evidence-based `reason`.
- **Optional LLM output:** `context_needed`, indicating whether its judgment
  depends on supplied context.
- **Preparation code:** Supplies actual context availability; the LLM must not
  invent metadata.
- **Decision code:** Derives the final decision using the inclusion guide.

- Refine prompts and compare candidates using **development examples only**.
- Inspect false positives, false negatives, and uncertainty.
- Save exact model versions, prompts, example selections, generation settings,
  and input-handling policies.
- Treat classified text as data, not instructions.
- Track refusals, malformed responses, and processing errors **separately from
  semantic uncertainty**.

**Self-reported confidence is not a calibrated probability.** Confidence scores
are not required deliverables.

**Output:** Selected classifier configuration and development comparison report.

## 7. Evaluate on the untouched human-labeled test set

Evaluate topic, geography, and the combined decision. **Report posts and comments
separately**, with a sampling-weighted combined estimate where appropriate.

| Measure | Purpose |
| --- | --- |
| Keep precision | Fraction of retained records humans judge eligible |
| Relevant-record recall | Fraction of human-eligible records retained |
| Uncertain rate | Fraction requiring unresolved semantic review |
| Error breakdown | Differences across topics, communities, years, lengths, languages, and context availability |
| Operational performance | Cost, throughput, invalid responses, and failures |

- Report confusion tables, denominators, and uncertainty intervals.
- State how human-uncertain records and model abstentions are handled; **do not
  silently drop them** to inflate performance.
- Recall should expose eligible records deferred as uncertain as well as
  wrongly excluded ones.
- Small subgroups may need more data.

Set acceptable precision/recall and review-capacity targets before inspecting
final test results. Development comparisons improve the model; held-out
comparisons assess generalization. If test errors drive revisions, reserve a
fresh untouched sample for final evaluation.

**Output:** Evaluation report and a decision on full-corpus readiness.

## 8. Classify the full candidate corpus

Proceed **only after acceptable held-out performance** and a measured cost/runtime
estimate. Label posts from title/body, then comments from their text and available
post context. Do not propagate post predictions to comment decisions.

- Use **resumable batches**, stable IDs, output validation, and documented retries.
- Preserve every candidate record with labels and provenance; keep raw exports
  unchanged.
- Account separately for community exclusions, processing failures, and semantic
  uncertainty.
- Establish a **human-review path for uncertain cases**.

**Output:** Labeled corpus, run manifest, and completion/error accounting.

## 9. Audit and optional extensions

Human-review fresh samples of kept, excluded, and uncertain records. Compare
retention and uncertainty over time, across communities, and by context
availability. Investigate changes before interpreting substantive trends.
The audit describes the selected corpus, not all Reddit discussion.

- **If performance is weak:** Investigate rules, context, sampling gaps, and model
  errors first. Consider pretrained embeddings for clustering and diverse
  development sampling if needed. This uses an existing self-supervised model;
  it does not require training one.
- **If LLM inference is too costly:** Benchmark embeddings plus a small supervised
  classifier, or validated LLM-label distillation, against human reference labels.
  Retain an untouched human-labeled final test set.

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
| Reports | Development comparison, held-out evaluation, exclusions, and post-run audit |

Implementation and model execution are future work. Updating this plan does not
run sampling, labeling, filtering, or inference.

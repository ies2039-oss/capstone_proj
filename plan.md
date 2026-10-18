Start with a **small pilot that produces a reliable relevance filter**. Once it works on held-out examples, apply it to the full dataset.

The output should be your original records **plus relevance labels and confidence scores**, so every filtering decision remains traceable.

### 1. Write your inclusion rules

Use two separate criteria:

| Criterion | Include | Exclude |
|---|---|---|
| **Topic relevance** | Foreign workers, labor migration, work visas, employer sponsorship, student employment, or immigration enforcement linked to employment | Immigration discussion without a labor/employment connection; unrelated keyword matches |
| **US relevance** | US policies, institutions, workers, or labor-market consequences; comparisons involving the US | Discussions exclusively about other countries |

Use **uncertain** when the available text is insufficient.

Decide explicitly whether **offshore outsourcing** belongs in scope. Also keep practical visa questions: they can be relevant even when they express no political stance.

**Output:** A short labeling guide with examples and rules for ambiguous cases.

### 2. Inspect and prepare the CSVs

Process the large CSV in chunks rather than loading everything into memory.

- Identify the ID, text, date, subreddit, and post-ID columns.
- Check missing/deleted text and text-length distributions.
- Keep original text; create a separate text field for model input.
- For comments, attach the title/body of the parent post **when it exists in your downloaded posts**.
- Record whether post context was available.

Avoid removing punctuation, negations, or stopwords: these help convey meaning.

**Output:** A prepared dataset with stable IDs, original text, model-input text, and context-availability flags.

### 3. Create a labeling sample

Start with approximately **600 comments**:

- **300 development examples:** Spread across years, subreddits, and short/long comments.
- **300 held-out test examples:** Randomly sampled from the target comment corpus.

Keep the test examples separate from model development. If you also want to filter posts, evaluate them separately; performance on comments does not establish performance on posts.

**Output:** A labeling spreadsheet:

| record_id | text/context | topic_label | us_label | reason |
|---|---|---|---|---|
| … | … | relevant / irrelevant / uncertain | US / other / mixed / unclear | Short explanation |

Treat **mixed** as geographically eligible when US discussion is substantive.

### 4. Label the sample

Have your team label the examples using the guide. Independently label a shared subset—say **100 records**—then discuss disagreements.

If you repeatedly disagree about a category, revise the inclusion rule before training.

Do not force a definite label when the text lacks context. Keep those cases marked uncertain.

**Output:** An agreed labeled dataset and a revised labeling guide.

### 5. Generate embeddings for the pilot

Use a pretrained sentence embedding model to convert each model-input text into a vector:

\[
\text{comment text} \longrightarrow \text{embedding vector}
\]

You are **not training the embedding model from scratch**.

Before choosing the model, check the corpus’s languages and text lengths. An English-only model is appropriate only if you restrict the study to English; otherwise use a multilingual model and evaluate across languages. Long inputs also need an explicit truncation or chunking policy.

**Output:** An embedding matrix, matching record IDs, and saved model/preprocessing settings.

### 6. Train two small classifiers

Using the development examples, train:

1. **Topic classifier:** Relevant versus irrelevant.
2. **US-context classifier:** US/mixed versus other-country context.

Logistic regression is a reasonable starting point. Use cross-validation within the development set to select settings and decision thresholds.

Keep ambiguous examples for investigating uncertainty rather than silently treating them as negative examples.

**Output:** Two saved classifiers and their selected thresholds.

### 7. Evaluate on the untouched test set

Measure the **combined keep decision**, as well as each classifier separately.

| Measure | What it tells you |
|---|---|
| Precision | How much irrelevant material remains among retained records |
| Recall | How much relevant material the filter misses |
| Uncertain rate | How much the pipeline cannot confidently decide |
| Error breakdown | Whether particular years, subreddits, or text lengths cause problems |

Manually inspect false positives and false negatives. With only 300 test records, detailed subgroup estimates will be noisy; expand testing where errors or coverage gaps appear.

**Output:** A short evaluation report with metrics, example errors, and limitations.

**Do not process the full corpus until this pilot demonstrates useful performance.** If you revise the model after studying test errors, use a fresh test sample for the next evaluation.

### 8. Apply the filter to the full corpus

Generate embeddings in batches on HPC, save progress, and run both classifiers. You do not need a generative LLM for this stage.

Use three final outcomes:

| Decision | Rule |
|---|---|
| **Keep** | Both criteria pass their confidence thresholds |
| **Exclude** | At least one criterion confidently fails |
| **Uncertain** | Neither keep nor exclude can be assigned confidently |

Classifier probabilities are model scores, not guaranteed correctness probabilities. Choose thresholds from validation results rather than assuming that, for example, 0.9 means 90% accuracy.

**Output:** A scored dataset containing every original record.

### 9. Audit the resulting dataset

Compare retained, excluded, and uncertain proportions over time and across subreddits. Review fresh samples from each group.

A sudden change in retention might reflect **changing vocabulary or filter performance**, so investigate before interpreting it as a substantive trend.

**Output:** An audit showing corpus coverage and possible filtering bias.

### What your final deliverables should look like

The main file should contain:

| Column | Meaning |
|---|---|
| `record_id` | Original post/comment ID |
| `topic_score` | Model score for topic relevance |
| `us_score` | Model score for US context |
| `filter_decision` | Keep / exclude / uncertain |
| `context_available` | Whether parent-post context was included |
| `filter_version` | Model and labeling-rule version |

Retain the original fields alongside these columns, or join them through `record_id`.

You should finish with **a labeled sample, reproducible filtering code, saved models, an evaluation report, and the scored corpus**. Your polarization analysis then uses the retained records; relevance filtering itself does not assign stance or hostility scores.
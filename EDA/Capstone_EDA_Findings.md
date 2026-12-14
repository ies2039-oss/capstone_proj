# Immigration and International Labor on Reddit

[Open the interactive EDA report](./Capstone_EDA_English.html)

This analysis uses the retained Reddit corpus and the available policy, expression, and target-group labels. The main research window is 2023–2025. The report separates the analysis of existing scores from the analysis of H‑1B discussion in comments because the label coverage differs by record type.

## Main findings

- **Both scores are usually zero in the labeled sample.** The pair `(0, 0)` accounts for 70.6% of all records with both scores and 79.7% of scored posts from 2023–2025 with both scores.
- **H‑1B mentions increased sharply between 2025 Q2 and Q3.** The share of all retained comments mentioning H‑1B rose from 32.4% to 69.5%. Within 34 consistently observed subreddits, it rose from 52.9% to 74.4% after applying fixed 2023 subreddit weights.
- **The available 2023–2025 scores describe posts.** The label file covers 12,692 posts and zero comments from those years. All 12,022 labeled comments are from 2015. Scoring comments from the research window is required to estimate trends in their policy stance and hostility.

## Data coverage

**Share of retained records with a matching label row.** Each bar divides the count of matched records by the retained records of the same type and year. A match means the ID appears in `labels.csv`. A matched row may have a missing score.

`kept.parquet` contains **600,442** unique records from January 1, 2015 through December 31, 2025 UTC, with no missing timestamps. All **39,994** label rows matched by `record_id` (27,972 posts and 12,022 comments).

| Year | Retained comments | Retained posts | Labeled posts | Comments mentioning H‑1B | H‑1B mention rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 33,274 | 761 | 761 | 16,988 | 51.1% |
| 2024 | 93,069 | 2,331 | 2,331 | 56,533 | 60.7% |
| 2025 | 208,171 | 9,606 | 9,600 | 126,140 | 60.6% |
| **Total** | **334,514** | **12,698** | **12,692** | **199,661** | **59.7%** |

The 2025 comment sample is 6.3 times the size of the 2023 sample. Rates compare the share within each period. The counts show how much data supports each estimate.

## Score distributions

**Policy score distribution and expression score distribution.** Each bar shows the share at one score from −3 to +3 among records with that score available. Missing rates use the full sample as the denominator.

| Score | Valid n | Missing rate | Negative | Zero | Positive |
| --- | ---: | ---: | ---: | ---: | ---: |
| Policy | 34,418 | 13.9% | 16.3% | 79.2% | 4.6% |
| Expression | 39,745 | 0.6% | 1.0% | 84.9% | 14.1% |

Policy score −2 is the most frequent nonzero policy value (3,364 records). Expression score +2 is the most frequent nonzero expression value (3,529 records). The labels supply numeric values. Interpreting the direction of either scale requires the annotation guide.

**Policy and expression score sign by target group.** Each bar uses the group's available values for that score as its denominator. Rates for both signs are shown below. All 6,008 records with at least one target tag have a nonzero expression score, and all records with a nonzero expression score are tagged. Expression zero rates within the tagged groups therefore follow from how the tags appear in this file.

| Target group | Records | Valid policy n | Negative policy | Positive policy | Valid expression n | Negative expression | Positive expression |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Immigrants and foreign workers | 5,488 | 4,527 | 37.3% | 4.0% | 5,488 | 5.8% | 94.2% |
| Political groups | 544 | 479 | 42.8% | 16.1% | 544 | 14.7% | 85.3% |
| Other groups of people | 496 | 386 | 36.8% | 10.4% | 496 | 6.7% | 93.3% |
| Employers and recruiters | 398 | 368 | 67.1% | 3.5% | 398 | 11.1% | 88.9% |
| Government officials | 247 | 149 | 45.6% | 15.4% | 247 | 33.2% | 66.8% |
| No target group tag | 33,986 | 29,507 | 13.1% | 4.6% | 33,737 | 0.0% | 0.0% |

Employers and recruiters have the highest negative policy score share among the five tagged groups. Government officials have the highest negative expression score share and the smallest sample. Policy scores are missing for 98 of 247 records tagged with government officials (39.7%). Of the 6,008 tagged records, 5,488 (91.3%) include immigrants and foreign workers. There are 1,081 records with multiple target tags. Each appears once in its relevant groups and once overall.

## Joint score heatmaps

**Selected sample and group, plus the two largest tagged groups.** The x-axis is the policy score and the y-axis is the expression score. Each cell shows the percentage of records in that chart with both scores. The group heatmaps share a color scale within the selected sample. Selecting **Exclude (0, 0)** removes the central pair and recalculates the denominator. In the overall view, this changes the denominator from 34,418 to 10,127.

| Score pair (policy, expression) | Overall count | Share of complete pairs |
| --- | ---: | ---: |
| (0, 0) | 24,291 | 70.6% |
| (−2, 0) | 2,146 | 6.2% |
| (0, +2) | 1,388 | 4.0% |
| (0, +1) | 1,304 | 3.8% |
| (−1, 0) | 1,117 | 3.2% |

In the full sample, immigrants and foreign workers and political groups are the two largest tagged groups. Among complete pairs for immigrants and foreign workers, the most common cells are `(0, +1)` at 27.6% and `(0, +2)` at 26.1%. For political groups they are `(0, +2)` at 30.9% and `(−2, +2)` at 28.4%. In the 2023–2025 post sample, the central pair accounts for 79.7% of all complete pairs and 79.6% of complete pairs among posts mentioning H‑1B.

## Post score trends, 2023–2025

**Policy score bands by quarter.** The four bands are ≤ −2, 0, ±1, and ≥ +2. The denominator is posts in the selected sample and quarter with a valid policy score. Across the 12 quarters, zero is the largest band, ranging from 76.8% to 95.2% in all labeled posts. The ≤ −2 band changes more across quarters than the ≥ +2 band. For example, from 2025 Q2 to Q3 the lower band rose from 8.1% to 11.9% while the upper band moved from 0.5% to 0.3%.

**High expression scores by policy score sign.** Each line uses posts with both scores in one quarter and one policy sign category. The default numerator is posts with an expression score ≥ +2. The group filter adds a required target tag to the numerator. The denominator stays the same, so a group-filtered result is the share of all posts in that policy sign category with both the tag and the high score.

At the default threshold, 18.6% of negative-policy posts scored high on expression in 2024 Q4 (24 of 129), compared with 5.8% in 2025 Q3 (40 of 690). The early-quarter denominators are sometimes very small. For example, 57.1% in 2023 Q1 represents four of seven posts. Read those points with their counts, and treat the result as a numeric threshold comparison until the expression score has been validated against the intended hostility measure.

## Comments and subreddits, 2023–2025

**H‑1B mention rates with observed and fixed subreddit weights.** A comment counts once if its text matches forms such as H1B or H‑1B. The chart shows three lines.

1. **All retained comments.** The fraction mentioning H‑1B in each quarter.
2. **Common subreddits, observed.** The same rate for the 34 subreddits with at least 20 retained comments in every one of the 12 quarters. These subreddits account for 113,919 comments, or 34.1% of the research-window corpus.
3. **Common subreddits, fixed 2023 weights.** The weighted average of the 34 subreddit-specific rates, using each subreddit's share of 2023 comments within the common set in every quarter.

| Quarter | All comments | Common subreddits, observed | Common subreddits, fixed weights |
| --- | ---: | ---: | ---: |
| 2025 Q2 | 32.4% | 43.9% | 52.9% |
| 2025 Q3 | 69.5% | 79.2% | 74.4% |

With subreddit weights held constant, the mention rate increased by 21.5 percentage points within the 34 communities. H‑1B mentions measure the presence of the topic in the retained text. Measuring positions on a specific proposal, such as expanding H‑1B allocations, requires additional annotation.

**Eight subreddits with the most retained comments.** Switch between the share mentioning H‑1B within a subreddit and that subreddit's share of all retained comments in a quarter. The first view shows topic concentration. The second shows how much each subreddit contributes to the overall sample.

| Subreddit | Retained comments | H‑1B mention rate across 2023–2025 |
| --- | ---: | ---: |
| r/h1b | 17,233 | 97.4% |
| r/cscareerquestions | 10,403 | 94.3% |
| r/politics | 8,641 | 48.7% |
| r/immigration | 7,542 | 63.4% |
| r/layoffs | 6,004 | 92.5% |
| r/technology | 5,609 | 87.4% |
| r/recruitinghell | 5,256 | 91.6% |
| r/askpolitics | 4,395 | 60.6% |

From 2025 Q2 to Q3, the H‑1B mention rate in r/h1b was nearly flat (96.6% to 97.3%), while its contribution to all retained comments increased from 2.0% to 7.5%. In r/politics, the within-subreddit mention rate rose from 9.7% to 42.4%. These examples show how changing subreddit volume and changing topic frequency within a subreddit can both affect the pooled trend.

## Implications for the research question

The corpus supports a quarterly analysis of H‑1B discussion and subreddit composition. The post labels support descriptive score analysis and a pilot for the two score scales. The 2023–2025 comment-level polarization question still requires a labeled comment sample tied to an explicit policy proposition and validated definitions for stance and hostility. Parent post context is available for 61,041 of 334,514 research-window comments (18.2%), so context availability should be tracked during that annotation.

Every rate in this report describes the retained or labeled sample specified by its denominator. Differences across quarters are descriptive. Generalizing them to all Reddit activity or attributing them to a policy event would require additional data and a separate research design.

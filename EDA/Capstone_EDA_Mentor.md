# Mentor update: immigration and international labor on Reddit

[Open the streamlined interactive report](Capstone_EDA_Mentor.html).

## Current evidence

This preserved snapshot contains 39,994 Qwen-scored records. The 2023–2025 labels cover 12,692 posts and no comments; all 12,022 scored comments are from 2015. The subset is not random. Our planned full analysis covers 2015–2025.

- Keep policy and expression distributions and one overall X–Y heatmap, including (0,0). This pair accounts for 70.6% of complete pairs overall.
- Policy X runs from restrictive to open. X=0 means no clear directional stance, not necessarily centrism. Expression Y runs from explicit respect to hostility; Y=0 means neither qualifies.
- Post policy trends separate −1 and +1. Extreme hostility uses Y≥2. Trend points with fewer than 100 eligible records are hidden; hover gives counts.
- Nulls remain separate from zero. Score distributions and trends are preliminary descriptions, not validated measurements of public attitudes.

## After full scoring

1. Issue polarization: quarterly Sarle’s bimodality coefficient alongside X distributions; sensitivity excluding X=0.
2. Hostility proxy: signed mean Y and share Y≥2, with Y≥3 sensitivity. Explicit respect can offset hostility in the signed mean; these labels do not establish partisan affective polarization.
3. Joint shifts: administration-level X–Y heatmaps and exact 2D Wasserstein W₁ distances, using fixed equal axis weights and Euclidean cost.

Pool posts and comments for primary full-corpus estimates; compare record types separately. Compare Obama, Trump I, Biden, and Trump II within 2015–2025, supplemented by equal 180-day pre/post transition windows. Assess subreddit composition, thread weighting, missingness, and provenance. These numerical metrics assume spacing between ordinal categories; bimodality does not prove opposing camps and distance does not show the direction of change.

## Appendix

[Original topic and subreddit plots](Capstone_EDA_English.html#comment-trends) remain supplementary. H‑1B mention rates measure topic presence, not stance or polarization. Across 34 consistently observed communities, the fixed-weight rate rose from 52.9% in 2025 Q2 to 74.4% in Q3; those communities cover 34.1% of the research-window comments.

The mentor version removes coverage plots/tables, target-group sign charts, repeated group heatmaps, and the option to exclude (0,0). The originals remain unchanged. No new scoring outputs or full-corpus polarization results are included. Preliminary post-only metrics are now computed below.

## Computed pipeline demonstration

The interactive report now includes quarterly Sarle’s b, signed mean Y, Y≥2 prevalence, four administration-level X–Y heatmaps, and an exact 2D Wasserstein distance matrix. Calculations use 27,972 scored posts, preserving nulls separately.

| Administration | Posts | Sarle’s b | Mean Y | Y≥2 |
| --- | ---: | ---: | ---: | ---: |
| Obama (2015 onward) | 2,325 | 0.322 | 0.131 | 5.59% |
| Trump I | 11,617 | 0.385 | 0.088 | 4.10% |
| Biden | 5,371 | 0.308 | 0.134 | 5.75% |
| Trump II (2025) | 8,659 | 0.589 | 0.094 | 4.15% |

Biden–Trump II W₁ is 0.162 score units. This measures change, not its direction or increased polarization. Higher Sarle’s b can indicate two peaks, but does not by itself mean greater political division. Read it alongside the X-score distribution to check whether restrictive and open camps are both present. Means and distances assume spacing between ordinal categories. No intervals or composition adjustments are included in this demonstration.

Rebuild with `.venv/bin/python EDA/compute_polarization_metrics.py`. The script uses project Python for PyArrow/NumPy and `/opt/miniconda3/bin/python` for SciPy’s linear-programming solver; override the latter with `--solver-python`. Outputs: [metric values](polarization_metrics.json) and the embedded report data. Reload the HTML after rebuilding.

The mentor HTML also includes the eight-subreddit heatmap, with toggles for H‑1B mention rates and shares of retained comments.

Post policy-band and hostility-by-policy-direction trend plots now cover all quarters in 2015–2025, using the same 100-record minimum per point. Community-context plots retain 2023–2025.

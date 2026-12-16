# Capstone dashboard

The current report is `Capstone_EDA_Dec11.html`. It embeds its charts, aggregate
data, and research-question image, so it can be opened locally without a server.

## 📊 Live dashboard

[Open the live dashboard](https://ies2039-oss.github.io/capstone_proj/).

Pages is enabled with GitHub Actions. The
[`Publish dashboard` workflow](../.github/workflows/dashboard-pages.yml)
publishes updates pushed to `main`. It also supports
**Actions → Publish dashboard → Run workflow**.
The workflow packages the saved HTML; it does not rerun model scoring or upload
the large source datasets.

The report covers 600,442 scored records: 27,988 posts and 572,454 comments.
Record-type selectors update quarterly trends, counts, polarization metrics,
and administration comparisons. The section rail provides navigation.

## For readers outside the project

Viewing the live site or opening the saved HTML requires no NYU account or source
records. [Methods](../docs/METHODS.md) explains the pipeline; [Data availability](../docs/DATA_ACCESS.md)
explains which reproduction steps require authorized data access. The public
site packages aggregate results and the saved codebook; it does not provide the
underlying corpus. Historical codebook version names are preserved in the saved
report and do not imply that scoring is still awaiting execution.

## Updating the report

1. Edit the builder or its `dec11_*` source files for persistent design changes.
2. Rebuild with `python EDA/build_eda_dec11.py` in an environment containing
   NumPy and PyArrow. The builder currently invokes SciPy through the local
   `/opt/miniconda3/bin/python` interpreter.
3. Commit the generated `EDA/Capstone_EDA_Dec11.html` and changed source files.
4. Push to `main`. The workflow publishes the new HTML at the same URL.

New local data alone does not update the website. Rebuild and push the generated
HTML after changing scores or metadata. The builder requires local
`dataset/scoring/FINAL/labels.csv` and `dataset/labeling/FINAL/kept.parquet`.

To prepare the deployment locally:

```sh
python EDA/prepare_pages.py --output /tmp/capstone-dashboard-site
```

This publishes the current dashboard, the linked historical report, and the
small ID reconciliation report. Documentation links point to files in GitHub.
Historical dated reports remain unchanged. The site is publicly accessible.

### Election-cycle analysis

The Dec 11 dashboard includes monthly May–November comparisons for 2016, 2020,
and 2024: relevant-record volume, restrictive/open policy shares, and strong
hostility. `election_cycle.py` supplies aggregation to `build_eda_dec11.py`;
`dec11_election.html` and `dec11_election.js` render the section. Aggregates are
saved in `election_cycles_Dec11.json` and embedded in the standalone HTML.
The shared posts/comments/combined selector updates every election panel and
its descriptive takeaway. Valid-axis denominators include zero scores and
exclude nulls; volume includes all selected relevant records. No second-pass
experimental labels are used. November includes both pre- and post-election records. These are descriptive
trends, not election effects.

The Codebook section embeds the current relevance rubric from
`labeling/inference/corpus_prompt.md` alongside the scoring codebook. The builder
uses Pandoc to render its Markdown; definitions stay in their original source.

### Result interpretations

`result_interpretations.py` adds concise findings through
`dec11_interpretations.js`, using the same embedded aggregates and selectors as
the charts. The builder applies it after the election and codebook sections.
The appendix is removed. Second-pass experiment results are reserved for
separate evaluation and are not included in this dashboard.

`interpretation_verification.json` records source hashes, checked aggregates,
and numerical corrections from the December 14 raw-data audit. Interpretation
logic was exercised across every selector option and all quarter choices;
browser rendering was unavailable in that session. The community section keeps
its existing hidden state. Election interpretations use May–October endpoints;
November remains visible as context.

Administration policy distributions appear below the summary table and use the
same selected records as Sarle’s b. Each bar divides its X-score count by valid
X scores in the term; the both-nonzero view uses records with both axes nonzero.
All four charts share a percentage scale within the selected view.

The administration W₁ matrix combines including-zero distances in its upper
triangle and both-axes-nonzero distances in its lower triangle. Its diagonal is
blank, both halves share a color scale, and only record type changes this matrix.

### Findings aligned with the final report (December 15)

`dec11_interpretations.js` computes chart-specific findings from embedded data;
`result_interpretations.py` supplies the measurement and overall findings.
The overall synthesis follows the final report's Results and Discussion, using
pooled posts and comments. `report_findings_source.json` records source provenance
and interpretation limits. The second-pass summary distinguishes valid outputs
from unresolved failures; repeated model agreement is not human validation.
Election takeaways follow the plotted May–November window. The data, scoring
rubrics, chart aggregation, and selector behavior are unchanged by this update.

Administration policy bars and 2D distributions are separate expandable groups.
Opening a group redraws its charts; table headers expose hover/focus explanations.
`refine_dashboard_layout.py` keeps subtitles before selectors and supplies the
Sarle explanation and selected-quarter hover guidance.

### Typography

`dec11_typography.css` defines the five HTML type tokens, their weights and line
heights, chart font sizes, full-width prose, and heading spacing.
`dashboard_typography.py` normalizes legacy template/inline declarations and
embeds the stylesheet in the standalone report. `dec11_plot.js` applies chart
fonts to every Cartesian axis, legend, annotation, heatmap label, and colorbar;
it also gives labels more margin and wraps long legends. Chart explanation notes use 16px body text. HTML text is at least
14px; chart ticks and cells use 13px, axis/legend titles use 14px at weight 500.
The navigation hides label spans on narrow screens rather than shrinking text.
The Wasserstein publication exporter reads the same chart tokens and converts
CSS pixels to print points. Historical dashboards and bundled Plotly source are
preserved. Rebuild with `build_eda_dec11.py` to retain these styles after updates.

The public data cleanup removes record-level files while retaining the saved
HTML, aggregate metrics, rubrics, and `scoring/FINAL/reconciliation.json`.
Pages packaging is verified from a staged checkout containing no raw corpus.

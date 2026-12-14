# Capstone dashboard

The current report is `Capstone_EDA_Dec11.html`. It embeds its charts, aggregate
data, and research-question image, so it can be opened locally without a server.

## Live site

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

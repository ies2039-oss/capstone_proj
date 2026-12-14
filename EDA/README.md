# Capstone dashboard

The current report is `Capstone_EDA_Dec11.html`. It embeds its charts, aggregate
data, and research-question image, so it can be opened locally without a server.

## Live site

Expected URL after the owner enables Pages:
https://ies2039-oss.github.io/capstone_proj/

Repository owner: select **Settings → Pages → Source → GitHub Actions**.
The `Publish dashboard` workflow publishes updates pushed to `main`. It also
supports **Actions → Publish dashboard → Run workflow** after enabling Pages.
The workflow packages the saved HTML; it does not rerun model scoring or upload
the large source datasets.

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

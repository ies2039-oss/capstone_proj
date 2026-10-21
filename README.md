# US international labor research

Explore Reddit discussion of foreign/immigrant labor in a US context.
**Start with the [research plan](plan.md).**

## Project navigation

| Task | File |
| --- | --- |
| Follow the filtering and evaluation pipeline | [Research plan](plan.md) |
| Understand relevance labels | [Inclusion rules](small_pilot/inclusion_rule.md) |
| Inspect and prepare records with post context | [Preparation notebook](small_pilot/data_inspection.ipynb) |
| Understand the extraction query and limitations | [October 17 search notes](dataset/international_labor_usa_search_notes_2026-10-17.md) |
| Read initial posts/comments findings | [EDA report](dataset/initial_eda/review.md) |
| Inspect numerical summaries | [EDA summary](dataset/initial_eda/summary.json) |
| Regenerate numerical summaries | [EDA script](dataset/initial_eda.py) |
| Configure the archive MCP connection | [Setup instructions](dataset/README.md) |

## Original research exports

The October 17 exports remain in **`dataset/`**:

- [Posts CSV.GZ](dataset/international_labor_usa_posts_2000-01-01_2026-10-17.csv.gz): 109,833 records.
- [Comments CSV.GZ](dataset/international_labor_usa_comments_2000-01-01_2026-10-17.csv.gz): 1,550,118 records; stored with Git LFS.
- [Keyword inventory CSV.GZ](dataset/international_labor_usa_keywords_2026-10-17.csv.gz): 88 keyword-group pairs.
- [Extraction manifest](dataset/international_labor_usa_manifest_2026-10-17.json): query, dates, counts, and checksums.
- [Compression manifest](dataset/international_labor_usa_compressed_files_2026-10-17.json): compression sizes and verification metadata.

These are **keyword-selected candidates**, not relevance-validated records or
complete threads. Matching data ends August 31, 2026, despite the requested
October 17 endpoint. Preserve raw exports; apply planned exclusions and labels
to derived records.

## Folder roles

- **`dataset/`:** Original exports, extraction documentation, MCP setup, and EDA.
- **`dataset/initial_eda/`:** Written report and generated numerical summary.
- **`small_pilot/`:** Labeling guide and full-corpus preparation notebook.
  The notebook does not select or label a pilot sample.
- **Local configuration:** `.codex/`, `.cursor/`, `.mcp.json`, and `.csmap-key`
  support local archive access. Credentials must remain private.

**The latest EDA covered all 109,833 posts and 1,550,118 comments**, reading both
`.csv.gz` exports with Conda Python to handle NUL characters in comments. Rerunning `initial_eda.py` updates **only `summary.json`**;
the written `review.md` was updated separately from those results. The preparation
notebook is a separate tool and currently expects uncompressed `.csv` inputs;
updating it to read compressed inputs is planned.

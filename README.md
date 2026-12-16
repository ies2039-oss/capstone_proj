# U.S. Immigrant-Labor Discourse on Reddit

How do policy preferences and interpersonal expression change in Reddit discussions
of immigrant labor? This capstone studies these two dimensions across 2015–2025
using relevance filtering, Qwen annotation, human review, and descriptive analysis.

## 📊 Explore the live dashboard

**[Open the interactive dashboard →](https://ies2039-oss.github.io/capstone_proj/)**

Compare posts, comments, and their combined distributions, quarterly trends,
presidential administration windows, and election cycles. No NYU account,
archive access, or GPU is needed to view the results.

## Explore the project

| Interest | Start here |
| --- | --- |
| Research design, pipeline, and limitations | [Methods and project guide](docs/METHODS.md) |
| Data source, access, and sharing | [Data availability](docs/DATA_ACCESS.md) |
| Relevance criteria: topic, geography, political content | [Corpus-labeling rubric](labeling/inference/corpus_prompt.md) |
| Policy and expression score definitions | [Scoring codebook](labeling/scoring_codebook.md) |
| Model execution and historical runs | [Inference documentation](labeling/inference/README.md) |
| Dashboard source and publishing | [Dashboard documentation](EDA/README.md) |

## Data and reproducibility

The source records come from NYU CSMaP’s Social Archive. Our contribution is the
selection, preparation, annotation, and analysis of a research subset; we did not
create the underlying Reddit archive.

The public branch contains code and aggregate results; record-level research
datasets are kept local. The saved dashboard can be viewed independently of the
source data. Re-running
preparation or inference requires separately authorized data access and a suitable
computing environment. Access eligibility and redistribution permission must be
confirmed with the source provider; this public repository does not grant either.
See [data availability](docs/DATA_ACCESS.md) before downloading or reusing records.

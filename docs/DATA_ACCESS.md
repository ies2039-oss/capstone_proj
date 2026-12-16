# Data source, access, and sharing

## Provenance

The project used historical Reddit records supplied through NYU CSMaP’s Social
Archive. The project team defined a query, selected a research corpus, prepared
records, added labels, and produced aggregate analyses. The team did not create
the underlying archive or acquire ownership of Reddit users’ content by using it.

## What can be reproduced without source access?

Anyone can view the [dashboard](https://ies2039-oss.github.io/capstone_proj/),
inspect its aggregate statistics, read the rubrics, and inspect the analysis code.
The saved HTML embeds its plotting code and aggregates. GitHub Pages packages
that saved file; it does not download source records or run model inference.

Full data preparation, label reproduction, and inference require an independently
authorized copy of the records, the model, and a suitable environment. The expected
local inputs are `dataset/labeling/FINAL/kept.parquet` and
`dataset/scoring/FINAL/labels.csv`; they join on `record_id`.

Readers outside NYU should confirm eligibility, authentication, and permitted
uses with [CSMaP](https://csmapnyu.org/). We cannot promise access to the archive
or NYU computing resources. The [archive connection instructions](../dataset/README.md)
describe the original integration, not an entitlement to use the service. Never
reuse a teammate’s credentials or assume an old endpoint is still accessible.

## Public repository review: December 15, 2026

**The current branch excludes the historical raw exports and record-level
annotation files.** Local research copies are retained. The cleanup does not
erase previous commits or previously stored Git LFS objects. A public
redistribution permission for this particular archive has not been established
in the project documentation. The inventory below records what was removed;
see [the cleanup manifest](data_cleanup_manifest.json) for exact paths.

| Material reviewed | Finding before cleanup | Current treatment |
| --- | --- | --- |
| Raw post and comment exports | Two compressed CSV exports; comments use Git LFS | Removed from current Git tracking; local copies retained |
| Development/validation records | 38 CSV, JSONL, or Parquet files, including text/context, human annotations, predictions, and membership tables | Removed from current Git tracking, including inputs, predictions, review tables, and human annotations |
| Keyword inventory | One compressed CSV describing the search query | Retained as query metadata |
| Source code, prompts, and rubrics | Analysis implementation and annotation definitions | Retained; frozen snapshots unchanged |
| Aggregate results and documentation | Charts, numerical summaries, and manifests | Retained for dashboard packaging and provenance |
| Examples and notebook outputs | Some codebook examples quote records | Notebook outputs were cleared with local backups; illustrative codebook excerpts remain and require a separate release review |

The development/validation count includes both text-bearing and ID/label tables;
it is not a claim that every one of those files contains full text. Raw records
can also appear in JSON reasons, notebook outputs, review files, and archives.
Source manifests and hashes do not themselves establish redistribution rights.

## Recommended release boundary

Publish the methods, code, query definitions, permitted aggregate statistics,
and synthetic examples. Keep raw exports, prepared corpora, inference inputs,
and text-bearing review files in access-controlled research storage unless
redistribution has been explicitly cleared. Record IDs and derived annotations
also need a release decision; they are not automatically unrestricted.

Data access and permission to publish a downloadable dataset are separate.
Reddit’s [User Agreement](https://redditinc.com/policies/user-agreement) retains
users’ ownership rights, and its [Data API Terms](https://redditinc.com/policies/data-api-terms)
provide limited licenses for API use. Those terms do not establish the specific
agreement governing this third-party archive. Confirm that agreement with the
provider before choosing a data license or releasing records.

## Cleanup and Git history

The cleanup untracks 44 paths: 40 data files, two case-level review documents,
one target-tag correction file, and a desktop metadata file. All remain on the
original local filesystem. Saved outputs in two notebooks were cleared; complete
local notebook backups are excluded from Git. New payloads are ignored.

**Removing files from the current branch does not erase old commits, forks,
cached downloads, or Git LFS objects.**

Any further cleanup should review the retained illustrative excerpts and
coordinate a history rewrite with the repository owner and collaborators. Git LFS objects require separate review. A history
rewrite cannot retract copies already downloaded by others.

Do not run a blanket deletion of `dataset/`: it also contains access utilities,
prompt snapshots, manifests, and aggregate provenance used by this project.

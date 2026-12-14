# CSMaP team setup

For the scored analysis, use the
[live dashboard](https://ies2039-oss.github.io/capstone_proj/) and
[dashboard documentation](../EDA/README.md). The setup below concerns archive access.

Run one setup command in this repo’s `dataset/` directory, then talk to the archive through your own
Claude Code, Codex, or Cursor account. The script connects those apps to NYU's
existing hosted archive MCP server; it does not provide a model or subscription.

## Start

Install **Python 3.11+**, **Node.js 22.12+ with npm**, and the AI app you want to use.
Sign into that app with your own account. Clone this repo, open a terminal in the
repo root, and run:

```bash
cd dataset
python3 csmap setup
```

This installs the pinned bridge dependencies using `npm ci`, configures all three
clients for this project, initializes an MCP connection, and lists the available
tools. Downloads require internet access. A failed check exits with status 1 and
explicitly says the connection was not verified, even if config was saved.

The archive now requires an API key. Create your own at
[API access](https://csmap-social-archive.apps.cloud.rt.nyu.edu/api-access).
Setup prompts for it privately if missing. You can also save it beforehand:

```bash
python3 csmap login
```

The hidden prompt saves the key in `.csmap-key`, excluded from Git and created
with owner-only permissions on macOS/Linux. Each teammate supplies their own key.
The key is passed to the bridge through its environment, not command arguments
or generated client configuration. Alternatively, provide `CSMAP_API_KEY` in the
environment of the AI application. Never paste keys into chat or commit them.

To configure only one app:

```bash
python3 csmap setup --client claude
python3 csmap setup --client codex
python3 csmap setup --client cursor
```

On macOS/Linux, the executable shortcut is `./csmap setup`. On Windows use
`python csmap setup` if your Python installation uses `python` instead of `python3`.

## Chat after setup

Open `capstone_proj/dataset/` as the project folder in your AI app. All remaining
commands below assume your terminal is in that directory.

Start a **new session** in this repo after setup; existing sessions may not reload
tools. Each app may ask you to trust the project/server or approve a tool call.

| App | Next step | Generated project config |
| --- | --- | --- |
| Claude Code | Run `claude` in this folder; use `/mcp` to check the server | `.mcp.json` |
| Codex | Open this trusted project in local Codex, or run `codex` here; check MCP settings or CLI `/mcp` | `.codex/config.toml` |
| Cursor | Open this folder in Cursor, check MCP settings, and use Agent chat | `.cursor/mcp.json` |

Example first prompt:

> Use csmap-social-archive to inspect the available tools and archive date coverage.
> Then help me explore posts mentioning immigrant labor in January 2024.
> Explain the filters and returned fields before downloading data.

The setup does not call archive data tools or download research records. The
connection check lists tool names without using an LLM. It verifies the bridge
and server, not the app's login, project trust, or tool enablement. Confirm tool
availability in the app too. This targets local clients, not hosted cloud sessions.

## How it works

```text
Your AI app -> local mcp-remote bridge -> NYU hosted SSE MCP server -> archive
```

The supplied archive MCP PDF documents this endpoint and says no login is required:

```text
https://csmap-mcp-g-csmap-reddit.apps.cloud.rt.nyu.edu/sse
```

The bridge is pinned to `mcp-remote` 0.1.38. It gives every app the same stdio
connection, including Codex, whose documented transports are stdio and Streamable
HTTP. The bridge uses `--transport sse-only` for the archive's documented endpoint.
No new archive server is hosted and no model API keys are needed by this script.
An archive API key is required.
Each assistant retains its own model access and billing.

## Sharing through Git

Commit the command, bridge, tests, README, `archive.json`, `package.json`, and `package-lock.json`. Generated
client configurations and `node_modules` are ignored because the configs contain
local absolute paths. Each teammate runs setup after cloning. After pulling a
dependency update, rerun setup. If you move the repo or Node installation, review
and remove just this server's old config entry, then rerun setup.

The script preserves unrelated JSON settings and appends a TOML server table
without rewriting other Codex settings. It creates a timestamped backup before
changing an existing file. Identical configuration is left untouched. A different
server entry with the same name is refused rather than overwritten. The script
does not edit home-directory settings or install the AI applications themselves.

The endpoint and transport strategy live in `archive.json`, so you can update
them centrally when CSMaP provides new connection details. If you change these,
remove only the old `csmap-social-archive` entry from each generated config and
rerun setup; a conflicting existing entry is deliberately refused.

### Live verification on October 12, 2026

Dependency installation, offline lockfile installation, configuration generation,
and the local tests passed. The documented endpoint did **not** complete
the live MCP connection: a direct request returned **HTTP 401 Unauthorized**;
the bridge triggered OAuth handling, then registration returned HTTP 404.
The response body explicitly says `API key required`, instructs users to create
a key at `/api-access`, and requires `Authorization: Bearer <key>`. The setup now
supports this requirement. With a locally supplied key, the authenticated check
successfully initialized `Redd-Archiver MCP Server` and listed 11 tools: search,
list_posts, list_comments, get_stats, top_subreddits, subreddit_timeseries,
subreddit_users, user_comments, user_communities, user_posts, and user_timeseries.
This verifies the bridge and archive; availability inside each AI application
still depends on project trust, app login, and enabling the MCP server.

## Diagnostics

```bash
python3 csmap setup --dry-run
python3 csmap doctor
python3 csmap doctor --timeout 60
python3 csmap setup --skip-check
python3 -m unittest discover -s tests -v
```

`--dry-run` validates and previews config without writing or installing. It still
requires the local prerequisites. `--skip-check` installs/configures but marks the
connection unverified; use `doctor` later. If the server cannot be reached, check
the endpoint, network/VPN requirements, server availability, and Node version.
Do not disable TLS verification. Managed AI clients may restrict MCP servers.

## Implementation references

- [Claude Code MCP and project configuration](https://code.claude.com/docs/en/mcp)
- [Codex MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)
- [Codex project configuration and trust](https://learn.chatgpt.com/docs/config-file/config-basic)
- [Cursor MCP project configuration](https://cursor.com/docs/mcp)
- [mcp-remote bridge and transport options](https://github.com/punkpeye/mcp-remote)

## Research dataset (October 17, 2026)

This directory contains the MCP setup; `raw/` contains the gzip-compressed CSV exports, manifests, and extraction notes.
The preparation notebook in `../preparation/` will write derived records to `prepared/`:

- [international_labor_usa_posts_2000-01-01_2026-10-17.csv.gz](raw/international_labor_usa_posts_2000-01-01_2026-10-17.csv.gz): 109,833 posts.
- [international_labor_usa_comments_2000-01-01_2026-10-17.csv.gz](raw/international_labor_usa_comments_2000-01-01_2026-10-17.csv.gz): 1,550,118 comments (Git LFS).
- [international_labor_usa_keywords_2026-10-17.csv.gz](raw/international_labor_usa_keywords_2026-10-17.csv.gz): all searched keywords and their roles.

Requested dates: January 1, 2000 through October 17, 2026. Actual matching records
span October 25, 2005 through August 31, 2026 UTC. These are US-context keyword
matches, not verified author locations or complete Reddit threads. See
[international_labor_usa_search_notes_2026-10-17.md](raw/international_labor_usa_search_notes_2026-10-17.md) for the exact query and
limitations, and the extraction and compressed-file JSON manifests for counts,
checksums, and validation details.

Install Git LFS once from <https://git-lfs.com/>, then run from this `dataset/` directory:

```bash
git lfs install
git pull
git lfs pull
```

To unpack the downloaded CSVs while keeping the compressed copies:

```bash
python3 - <<'PYTHON'
from pathlib import Path
import gzip
import shutil
for archive in Path('raw').glob('international_labor_usa_*.csv.gz'):
    csv_path = archive.with_suffix('')
    if csv_path.exists():
        print(f'Already exists: {csv_path}')
        continue
    with gzip.open(archive, 'rb') as source, csv_path.open('xb') as target:
        shutil.copyfileobj(source, target)
    print(f'Extracted {csv_path}')
PYTHON
```

Raw CSVs and API keys stay local and are excluded from Git. You can also read
`.csv.gz` files directly in tools that support gzip compression.


## Final analysis exports

`labeling/FINAL/` contains CSV and Parquet versions of two datasets:

- `kept`: 600,442 records for analysis.
- `all_candidates`: 600,711 records initially marked keep or uncertain, with
  final decisions for that cohort, including 269 exclusions.

`created_at_utc` is the record's own timestamp. `record_type` distinguishes
posts from comments. Use `post_join_id` to group threads and `subreddit` to
group communities. `context_status` describes whether a comment's parent
post was found and had usable text. Posts use `not_applicable`.
`decision_source` identifies who assigned the final decision, and
`review_reason` records the rationale for review overrides. The export also
preserves Qwen's original labels and reason.

## Scored analysis

`scoring/FINAL/labels.csv` contains one score row per retained record: 600,442
unique IDs matching `labeling/FINAL/kept.parquet`, with no missing, extra, or
duplicate IDs. Join the two local files on `record_id` for analysis.
The tracked [reconciliation report](scoring/FINAL/reconciliation.json) records
these checks; the large input files stay local. Published charts embed aggregate
data and are updated by rebuilding the dashboard and pushing it to `main`.

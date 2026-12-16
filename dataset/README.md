# Data source and research utilities

The Reddit data was consolidated by NYU CSMaP’s Social Archive. This project
selected and analyzed a subset; source datasets are not distributed here.
See [Data source](../docs/DATA_ACCESS.md) and [Methods](../docs/METHODS.md).

## Archive connection utility

The `csmap` utility configures the archive MCP connection for local research.
It requires Python 3.11+, Node.js 22.12+, and an archive API key.

From the project root:

```bash
cd dataset
python3 csmap setup
```

Use `python3 csmap login` to save your key locally and `python3 csmap doctor`
to check the connection. Credentials and generated client settings are ignored
by Git. The server endpoint is configured in `archive.json`.

## Local analysis inputs

- `labeling/FINAL/kept.parquet`: retained records and supplied context.
- `scoring/FINAL/labels.csv`: policy and expression scores, joined by `record_id`.

The published dashboard uses saved aggregate results. See the
[dashboard documentation](../EDA/README.md) for building and publishing it.

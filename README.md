# Web Info Extractor

Extract a web page's title and unique HTTP(S) links from its HTML. Relative links
are resolved against the final response URL, preserving first appearance order.

## Usage

Requires Python 3.10+ and uv.

For Python 3.10 on Windows with non-ASCII directory names, first set
`$env:PYTHONUTF8 = "1"` in PowerShell (or `set PYTHONUTF8=1` in CMD).

```sh
uv sync --locked
uv run --locked web-info-extractor https://example.com/
```

The command prints `Title:`, `Links:`, and one absolute URL per line. Requests
time out after ten seconds. Retrieval errors go to stderr with exit status 1.
Fragment-only references are resolved as ordinary HTTP(S) links. It processes
server HTML, including links that are present before JavaScript runs.

## Development

```sh
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit install
uv run pre-commit run --all-files
```

Codex assisted implementation, tests, and configuration. Verification uses offline
HTTP mocks, coverage measurement, linting, and a real-page smoke run.

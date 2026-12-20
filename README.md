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

## Build and verify

```sh
uv build
uv venv /tmp/web-info-extractor-wheel
uv pip install --python /tmp/web-info-extractor-wheel/bin/python dist/*.whl
/tmp/web-info-extractor-wheel/bin/python tools/verify_wheel.py
```

On Windows, create the verification environment at a separate path and use its
`Scripts/python.exe`. The verification script checks that the import comes from
the installed distribution and validates title extraction and ordered links
without making network requests.

## Docker

Docker Desktop or Docker Engine must be running with Linux containers enabled.

```sh
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

The image includes Python, uv, locked development dependencies, source code and
tests. Its default command runs the complete pytest suite and returns its exit
status. The host virtual environment is excluded from the build context.

## Continuous integration

The [workflow](.github/workflows/ci.yml) runs on pushes and pull requests targeting
`main`. It runs pytest with coverage, Ruff lint and formatting checks, builds the
wheel and sdist, verifies the wheel in a separate environment, and builds and runs
the Docker image. Python distributions are available in the workflow run's
`python-distributions` artifact.


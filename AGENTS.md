# Development instructions

Build a small Python command-line tool that fetches a URL and returns its title,
ordered unique HTTP(S) links, and link count. Use uv, requests, and beautifulsoup4.

Keep package code under src/web_info_extractor and tests under tests. Separate HTML
parsing from HTTP access. Use descriptive names, type hints, and small functions.
Provide an HTML parsing function and a class responsible for fetching pages.
Set a request timeout and report failures clearly. Keep business code below 150
nonblank, noncomment lines. Avoid unrelated features.

Implement and verify one development stage at a time. Commit each finished stage.
Inspect generated changes and report actual command results. Never fabricate test
results or development history. Automated tests must simulate HTTP responses.

## Verified project structure and checks

- src/web_info_extractor/__init__.py contains PageInfo, parse_html,
  WebInfoExtractor, ExtractionError, and the main CLI entry point.
- tests/test_extractor.py contains offline parsing, HTTP failure, timeout,
  redirect-base, input validation, and CLI behavior tests.
- tools/run_ruff.py invokes the project's installed Ruff for both hooks.
- pyproject.toml and uv.lock define runtime and development dependencies.

Run `uv sync --locked` before development. On Windows with Python 3.10 and a
non-ASCII checkout path, set `PYTHONUTF8=1` before invoking Python-based tools.
Run `uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing`.
Require 100% statement coverage and at least 50% branch coverage for business code.
Inspect uncovered branches and never use coverage exclusions to inflate results.
Current tests cover all 64 statements and all 12 branch outcomes.

Run `uv run ruff check .` and `uv run ruff format --check .`.
Install hooks with `uv run pre-commit install`, then verify with
`uv run pre-commit run --all-files`. Both Ruff lint and format checks must pass
before every commit. Keep the two required runtime libraries actively used.
For a real-page smoke check run `uv run web-info-extractor https://example.com/`.

## Packaging and delivery

- Build wheel and sdist with `uv build`; keep generated distributions out of Git.
- Verify the wheel in a separate virtual environment using tools/verify_wheel.py.
- Dockerfile installs locked development dependencies and defaults to all pytest
  tests. Never copy the host virtual environment into the image.
- Build with `docker build -t web-info-extractor:0.1.0 .` and verify with
  `docker run --rm web-info-extractor:0.1.0`.
- .github/workflows/ci.yml checks tests and Ruff, verifies distributions and Docker,
  and saves the python-distributions artifact. Confirm an actual successful run.

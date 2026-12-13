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

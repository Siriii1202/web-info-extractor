"""Verify an installed wheel using deterministic HTML without network access."""

from pathlib import Path

import web_info_extractor
from web_info_extractor import parse_html

html = """<title>Package verification</title>
<a href="/docs">Docs</a><a href="/docs">Duplicate</a>
<a href="https://example.com/about">About</a>"""
info = parse_html(html, "https://example.com/")
assert info.title == "Package verification"
assert info.links == ["https://example.com/docs", "https://example.com/about"]
assert info.link_count == 2
installed_path = Path(web_info_extractor.__file__).resolve()
assert "site-packages" in installed_path.parts
print("Imported from:", installed_path)
print("Title:", info.title)
print("Links:", info.link_count)
for link in info.links:
    print("-", link)

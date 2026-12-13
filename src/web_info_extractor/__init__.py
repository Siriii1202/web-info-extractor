"""Extract page titles and ordered HTTP links."""

import argparse
import sys
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    """Information extracted from one HTML page."""

    title: str
    links: list[str]

    @property
    def link_count(self) -> int:
        return len(self.links)


def parse_html(html: str, base_url: str) -> PageInfo:
    """Resolve and deduplicate HTTP(S) links in their first-seen order."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links = []
    seen = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href:
            continue
        try:
            url = urljoin(base_url, href)
            parts = urlsplit(url)
        except ValueError:
            continue
        if parts.scheme in ("http", "https") and parts.hostname and url not in seen:
            seen.add(url)
            links.append(url)
    return PageInfo(title, links)


class ExtractionError(Exception):
    """A page could not be retrieved."""


class WebInfoExtractor:
    """Retrieve HTML with a finite timeout and parse the final response URL."""

    def __init__(self, timeout: float = 10.0):
        if timeout <= 0:
            raise ValueError("Timeout must be positive")
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        try:
            parts = urlsplit(url)
            if parts.scheme not in ("http", "https") or not parts.hostname:
                raise ValueError("URL must be an absolute HTTP(S) URL")
        except ValueError as error:
            raise ExtractionError(str(error)) from error
        try:
            response = requests.get(
                url,
                headers={
                    "User-Agent": (
                        "WebInfoExtractor/0.1.0 (+https://github.com/Siriii1202/web-info-extractor/issues)"
                    )
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
        except requests.RequestException as error:
            raise ExtractionError(f"Could not fetch {url}: {error}") from error
        return parse_html(response.content, response.url)


def main() -> int:
    """Print a page title and its unique links."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Absolute HTTP(S) page URL")
    args = parser.parse_args()
    try:
        info = WebInfoExtractor().extract(args.url)
    except ExtractionError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Title: {info.title}")
    print(f"Links: {info.link_count}")
    for link in info.links:
        print(f"- {link}")
    return 0

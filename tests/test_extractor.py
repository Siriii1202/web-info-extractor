"""Offline behavioral tests for parsing, HTTP handling, and the CLI."""

from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import (
    ExtractionError,
    PageInfo,
    WebInfoExtractor,
    main,
    parse_html,
)


def test_title_and_ordered_links():
    html = """<title>Example Page</title><a href="/docs">Docs</a>
    <a href="https://example.com/about">About</a><a href="/docs">Again</a>
    <a href="//other.test/path">Other</a>"""
    result = parse_html(html, "https://example.com/")
    assert result.title == "Example Page"
    assert result.links == [
        "https://example.com/docs",
        "https://example.com/about",
        "https://other.test/path",
    ]
    assert result.link_count == 3


def test_missing_title_and_invalid_links():
    html = """<a>Missing</a><a href="">Empty</a><a href="  ">Space</a>
    <a href="mailto:a@b.test">Mail</a><a href="javascript:void(0)">JS</a>
    <a href="ftp://example.com">FTP</a><a href="http://[broken">Bad</a>"""
    assert parse_html(html, "https://example.com/") == PageInfo("", [])


def test_empty_page():
    assert parse_html("", "https://example.com/") == PageInfo("", [])


def test_fragments_and_empty_title():
    result = parse_html('<title></title><a href="#part">Part</a>', "https://a.test/")
    assert result == PageInfo("", ["https://a.test/#part"])


def test_request_uses_timeout_and_redirect_base(monkeypatch):
    response = Mock(content=b'<title>X</title><a href="child">C</a>')
    response.url = "https://example.com/final/"
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    result = WebInfoExtractor(timeout=3).extract("https://example.com/start")
    get.assert_called_once_with(
        "https://example.com/start",
        headers={
            "User-Agent": "WebInfoExtractor/0.1.0 (+https://github.com/Siriii1202/web-info-extractor/issues)"
        },
        timeout=3,
    )
    response.raise_for_status.assert_called_once_with()
    assert result == PageInfo("X", ["https://example.com/final/child"])


@pytest.mark.parametrize(
    "error", [requests.Timeout("late"), requests.ConnectionError("offline")]
)
def test_network_failure(monkeypatch, error):
    monkeypatch.setattr(requests, "get", Mock(side_effect=error))
    with pytest.raises(ExtractionError, match="Could not fetch"):
        WebInfoExtractor().extract("https://example.com/")


def test_http_error(monkeypatch):
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("404")
    monkeypatch.setattr(requests, "get", Mock(return_value=response))
    with pytest.raises(ExtractionError, match="404"):
        WebInfoExtractor().extract("https://example.com/")


@pytest.mark.parametrize("url", ["relative", "ftp://a.test", "http:///", "http://[bad"])
def test_invalid_input(url):
    with pytest.raises(ExtractionError):
        WebInfoExtractor().extract(url)


@pytest.mark.parametrize("timeout", [0, -1])
def test_invalid_timeout(timeout):
    with pytest.raises(ValueError, match="positive"):
        WebInfoExtractor(timeout)


@pytest.mark.parametrize("links", [[], ["https://example.com/docs"]])
def test_cli_success(monkeypatch, capsys, links):
    monkeypatch.setattr("sys.argv", ["web-info-extractor", "https://example.com/"])
    extract = Mock(return_value=PageInfo("Example", links))
    monkeypatch.setattr(WebInfoExtractor, "extract", extract)
    assert main() == 0
    extract.assert_called_once_with("https://example.com/")
    expected = f"Title: Example\nLinks: {len(links)}\n"
    expected += "".join(f"- {link}\n" for link in links)
    assert capsys.readouterr().out == expected


def test_cli_failure(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["web-info-extractor", "https://example.com/"])
    monkeypatch.setattr(
        WebInfoExtractor, "extract", Mock(side_effect=ExtractionError("failed"))
    )
    assert main() == 1
    assert capsys.readouterr().err == "Error: failed\n"

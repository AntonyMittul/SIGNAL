from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

USER_AGENT = "SIGNAL portfolio news reader/0.1 (+local development)"


@dataclass(frozen=True, slots=True)
class ContentResult:
    text: str | None
    status: str


def clean_text(value: str) -> str:
    lines = [re.sub(r"\s+", " ", line).strip() for line in value.splitlines()]
    return "\n".join(line for line in lines if line)


def extract_readable_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "header", "form", "aside"]):
        tag.decompose()
    container = soup.find(attrs={"itemprop": "articleBody"}) or soup.find("article") or soup.find("main") or soup.body
    if container is None:
        return ""
    paragraphs = [paragraph.get_text(" ", strip=True) for paragraph in container.find_all("p")]
    text = clean_text("\n".join(paragraphs))
    if len(text) < 400:
        text = clean_text(container.get_text("\n", strip=True))
    return text[:50000]


def robots_allow(url: str, client: httpx.Client) -> bool:
    parsed = urlsplit(url)
    robots_url = urljoin(f"{parsed.scheme}://{parsed.netloc}", "/robots.txt")
    try:
        response = client.get(robots_url)
        if response.status_code == 404:
            return True
        if response.status_code >= 400:
            return False
        parser = RobotFileParser()
        parser.set_url(robots_url)
        parser.parse(response.text.splitlines())
        return parser.can_fetch(USER_AGENT, url)
    except httpx.HTTPError:
        return False


def acquire_content(url: str, client: httpx.Client | None = None) -> ContentResult:
    owned_client = client is None
    client = client or httpx.Client(timeout=15.0, follow_redirects=True, headers={"User-Agent": USER_AGENT})
    try:
        if not robots_allow(url, client):
            return ContentResult(None, "robots_disallowed")
        response = client.get(url)
        if response.status_code in {401, 402, 403, 451}:
            return ContentResult(None, "access_restricted")
        response.raise_for_status()
        text = extract_readable_text(response.text)
        if len(text) < 400:
            return ContentResult(None, "insufficient_content")
        return ContentResult(text, "completed")
    except (httpx.HTTPError, UnicodeError):
        return ContentResult(None, "unavailable")
    finally:
        if owned_client:
            client.close()


def fetched_timestamp() -> datetime:
    return datetime.now(timezone.utc)

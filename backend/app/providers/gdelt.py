from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

logger = logging.getLogger(__name__)

TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "ref",
    "referrer",
    "utm_campaign",
    "utm_content",
    "utm_medium",
    "utm_source",
    "utm_term",
}


@dataclass(frozen=True, slots=True)
class GdeltArticle:
    title: str
    url: str
    normalized_url: str
    source_domain: str
    image_url: str | None
    language: str | None
    source_country: str | None
    discovered_at: datetime | None


class GdeltError(RuntimeError):
    """Raised when GDELT cannot provide a valid article response."""


def normalize_url(value: str) -> str | None:
    try:
        parsed = urlsplit(value.strip())
    except ValueError:
        return None
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return None
    host = parsed.hostname.lower().rstrip(".")
    port = parsed.port
    netloc = host
    if port and not ((parsed.scheme == "http" and port == 80) or (parsed.scheme == "https" and port == 443)):
        netloc = f"{host}:{port}"
    query = [(key, val) for key, val in parse_qsl(parsed.query, keep_blank_values=True) if key.lower() not in TRACKING_PARAMS]
    path = parsed.path.rstrip("/") or "/"
    return urlunsplit((parsed.scheme.lower(), netloc, path, urlencode(query), ""))


def parse_seen_date(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        logger.warning("Invalid GDELT seendate: %r", value)
        return None


def normalize_article(record: object) -> GdeltArticle | None:
    if not isinstance(record, dict):
        return None
    title = record.get("title")
    url = record.get("url")
    normalized = normalize_url(url) if isinstance(url, str) else None
    if not isinstance(title, str) or not title.strip() or not normalized:
        return None
    parsed = urlsplit(normalized)
    return GdeltArticle(
        title=title.strip(),
        url=url.strip(),
        normalized_url=normalized,
        source_domain=parsed.hostname or "",
        image_url=record.get("socialimage") if isinstance(record.get("socialimage"), str) else None,
        language=record.get("language") if isinstance(record.get("language"), str) else None,
        source_country=record.get("sourcecountry") if isinstance(record.get("sourcecountry"), str) else None,
        discovered_at=parse_seen_date(record.get("seendate")),
    )


class GdeltClient:
    def __init__(self, endpoint: str, max_records: int = 50, timespan: str = "7d", request_interval: float = 5.0, client: httpx.Client | None = None):
        self.endpoint = endpoint
        self.max_records = min(max_records, 250)
        self.timespan = timespan
        self.request_interval = max(request_interval, 0)
        self.client = client or httpx.Client(
            timeout=20.0,
            headers={"User-Agent": "SIGNAL portfolio news reader/0.1"},
        )

    def fetch(self, query: str) -> list[GdeltArticle]:
        params = {
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": self.max_records,
            "timespan": self.timespan,
            "sort": "DateDesc",
        }
        last_error: Exception | None = None
        for attempt in range(3):
            if attempt:
                time.sleep(max(self.request_interval, 5.0) * (2 ** (attempt - 1)))
            try:
                response = self.client.get(self.endpoint, params=params)
                if response.status_code == 429 or response.status_code >= 500:
                    response.raise_for_status()
                response.raise_for_status()
                payload = response.json()
                if not isinstance(payload, dict) or not isinstance(payload.get("articles"), list):
                    raise GdeltError("GDELT response did not contain an articles list")
                results: list[GdeltArticle] = []
                seen: set[str] = set()
                for record in payload["articles"]:
                    article = normalize_article(record)
                    if article and (article.language or "").casefold() == "english" and article.normalized_url not in seen:
                        results.append(article)
                        seen.add(article.normalized_url)
                if self.request_interval:
                    time.sleep(self.request_interval)
                return results
            except (httpx.HTTPError, ValueError, GdeltError) as exc:
                last_error = exc
                logger.warning("GDELT request failed (attempt %s/3): %s", attempt + 1, exc)
        raise GdeltError("GDELT request failed after retries") from last_error

    def close(self) -> None:
        self.client.close()

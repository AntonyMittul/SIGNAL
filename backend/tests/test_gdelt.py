import json
import unittest
from datetime import timezone

import httpx

from app.providers.gdelt import GdeltClient, normalize_article, normalize_url
from app.services.categorization import classify_article


class GdeltTests(unittest.TestCase):
    def test_normalizes_tracking_parameters_and_fragments(self):
        self.assertEqual(normalize_url("HTTPS://Example.com/story/?utm_source=x#read"), "https://example.com/story")

    def test_normalizes_valid_article_and_preserves_discovery_time(self):
        item = normalize_article({"title": "AI update", "url": "https://example.com/a", "seendate": "20261208T101530Z"})
        self.assertIsNotNone(item)
        self.assertEqual(item.discovered_at.tzinfo, timezone.utc)

    def test_client_deduplicates_and_discards_invalid_records(self):
        payload = {"articles": [
            {"title": "One", "url": "https://example.com/a?utm_source=x", "language": "English"},
            {"title": "Duplicate", "url": "https://example.com/a", "language": "English"},
            {"title": "Non English", "url": "https://example.com/non-english", "language": "German"},
            {"title": "Missing URL"},
        ]}
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, json=json.loads(json.dumps(payload)), request=request)
        client = GdeltClient("https://gdelt.test", request_interval=0, client=httpx.Client(transport=httpx.MockTransport(handler)))
        try:
            articles = client.fetch("ai")
        finally:
            client.close()
        self.assertEqual(len(articles), 1)

    def test_category_falls_back_to_technology(self):
        self.assertEqual(classify_article("A new factory opens"), "Technology")
        self.assertEqual(classify_article("OpenAI releases a new model"), "Artificial Intelligence")


if __name__ == "__main__":
    unittest.main()

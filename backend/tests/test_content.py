import unittest

from app.schemas.summary import SummaryPayload
from app.services.content import extract_readable_text


class ContentTests(unittest.TestCase):
    def test_extracts_article_paragraphs_and_removes_navigation(self):
        html = "<nav>Menu</nav><article><p>" + ("A useful technology paragraph. " * 30) + "</p></article><footer>Footer</footer>"
        text = extract_readable_text(html)
        self.assertIn("A useful technology paragraph", text)
        self.assertNotIn("Menu", text)
        self.assertNotIn("Footer", text)

    def test_validates_structured_summary(self):
        summary = SummaryPayload(
            short_summary="A concise summary.",
            detailed_summary="A grounded explanation.",
            key_points=["One", "Two", "Three"],
            why_it_matters="It provides useful context.",
        )
        self.assertEqual(len(summary.key_points), 3)


if __name__ == "__main__":
    unittest.main()

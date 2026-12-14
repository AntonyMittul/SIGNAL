from __future__ import annotations

import json

from app.schemas.summary import SummaryPayload


class GeminiSummarizer:
    def __init__(self, api_key: str, model_name: str):
        from google import genai

        self.model_name = model_name
        self.client = genai.Client(api_key=api_key)

    def summarize(self, title: str, source_text: str) -> SummaryPayload:
        from google.genai import types

        prompt = f"""You are summarizing a technology news article for SIGNAL.
Use only the supplied source text. Do not invent facts, quotes, dates, statistics, or implications.
Return entities as a simple list of important companies, people, products, and technologies.
Return valid JSON matching the requested schema.

Article title: {title}

Source text:
{source_text[:30000]}
"""
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
                response_schema=SummaryPayload,
            ),
        )
        parsed = getattr(response, "parsed", None)
        if parsed is not None:
            return SummaryPayload.model_validate(parsed)
        return SummaryPayload.model_validate(json.loads(response.text))

from __future__ import annotations

import json
import time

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
Write a concise, readable summary. The detailed summary should be 2–4 short paragraphs.
Key points should be 3–6 distinct, concise facts with no numbering.
Why it matters should be one clear paragraph explaining the significance for developers, companies, researchers, or users when relevant.
Use Markdown **bold** around a few important names, technologies, products, companies, or figures.
Return entities as a simple list of important companies, people, products, and technologies.
Return valid JSON matching the requested schema.

Article title: {title}

Source text:
{source_text[:30000]}
"""
        response = None
        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        response_mime_type="application/json",
                        response_schema=SummaryPayload,
                    ),
                )
                break
            except Exception as exc:
                message = str(exc)
                transient = any(code in message for code in ("429", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED"))
                if not transient or attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
        if response is None:
            raise RuntimeError("Gemini returned no response")
        parsed = getattr(response, "parsed", None)
        if parsed is not None:
            return SummaryPayload.model_validate(parsed)
        return SummaryPayload.model_validate(json.loads(response.text))

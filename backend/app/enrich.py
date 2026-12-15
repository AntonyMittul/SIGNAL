from __future__ import annotations

import argparse
from app.services.enrichment import enrich_pending

def main() -> None:
    parser = argparse.ArgumentParser(description="Acquire article text and optionally generate Gemini summaries")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    enrich_pending(args.limit)


if __name__ == "__main__":
    main()

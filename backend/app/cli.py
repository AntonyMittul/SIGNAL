import argparse

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.providers.gdelt import GdeltClient, GdeltError
from app.services.ingestion import ingest_query


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch technology news from GDELT into SIGNAL")
    parser.add_argument("--query", default='sourcelang:english ("artificial intelligence" OR "computer science" OR software OR developer OR programming OR cybersecurity OR technology OR startup OR "venture capital" OR semiconductor OR cloud)')
    args = parser.parse_args()
    settings = get_settings()
    client = GdeltClient(settings.gdelt_api_url, settings.gdelt_max_records, settings.gdelt_timespan, settings.gdelt_request_interval)
    try:
        try:
            with SessionLocal() as db:
                result = ingest_query(db, client, args.query)
                print(result)
        except GdeltError as exc:
            print(f"GDELT is temporarily unavailable: {exc}")
            print("The database is ready. Wait a few minutes and run the ingestion command again.")
    finally:
        client.close()


if __name__ == "__main__":
    main()

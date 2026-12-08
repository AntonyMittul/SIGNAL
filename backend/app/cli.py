import argparse

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.providers.gdelt import GdeltClient
from app.services.ingestion import ingest_query


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch technology news from GDELT into SIGNAL")
    parser.add_argument("--query", default='("artificial intelligence" OR "machine learning" OR cybersecurity OR robotics)')
    args = parser.parse_args()
    settings = get_settings()
    client = GdeltClient(settings.gdelt_api_url, settings.gdelt_max_records, settings.gdelt_timespan, settings.gdelt_request_interval)
    try:
        with SessionLocal() as db:
            result = ingest_query(db, client, args.query)
            print(result)
    finally:
        client.close()


if __name__ == "__main__":
    main()

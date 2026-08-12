import sys
import asyncio
import argparse
import logging
from src.scraper import LinkedInScraper
from src.exporter import DataExporter

# Setup execution logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("main")

def parse_args():
    """Configures command line argument flags."""
    parser = argparse.ArgumentParser(
        description="Production-ready LinkedIn Job Scraper CLI without authentication requirement."
    )
    parser.add_argument(
        "-k", "--keyword",
        type=str,
        default="Data Engineer",
        help="Job title or search keywords (e.g. 'Software Engineer', 'Data Engineer')"
    )
    parser.add_argument(
        "-l", "--location",
        type=str,
        default="Singapore",
        help="Target geographic location (e.g. 'Singapore', 'Brazil')"
    )
    parser.add_argument(
        "-m", "--limit",
        type=int,
        default=25,
        help="Maximum total number of job records to retrieve (default: 25)"
    )
    return parser.parse_args()

async def async_main():
    args = parse_args()

    logger.info("==================================================")
    logger.info(" Starting LinkedIn & Job Board Scraper")
    logger.info(f" Keyword : {args.keyword}")
    logger.info(f" Location: {args.location}")
    logger.info(f" Target  : {args.limit} records")
    logger.info("==================================================")

    scraper = LinkedInScraper(
        keyword=args.keyword,
        location=args.location,
        limit=args.limit
    )

    jobs = await scraper.run()

    if not jobs:
        logger.warning("No job data scraped. Terminating execution.")
        return

    logger.info("Processing and exporting dataset...")
    exporter = DataExporter(jobs)
    csv_path = exporter.to_csv("jobs.csv")
    json_path = exporter.to_json("jobs.json")

    logger.info(f"Execution finished. Output generated:\n - {csv_path}\n - {json_path}")

def main():
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        logger.info("Scraper execution halted by user.")
        sys.exit(0)

if __name__ == "__main__":
    main()
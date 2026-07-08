"""
Convenience entry point for running the spider without memorizing the
full `scrapy crawl` command.

Usage:
    python run_scraper.py
    python run_scraper.py --start-url "https://www.thewhiskyexchange.com/c/49/scotch-whisky"
    python run_scraper.py --max-pages 2
"""

import argparse

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from whisky_scraper.spiders.whisky_spider import WhiskySpider


def parse_args():
    parser = argparse.ArgumentParser(description="Run the Whisky Exchange scraper.")
    parser.add_argument(
        "--start-url", "-u",
        default=None,
        help="Category/listing page URL to start crawling from (defaults to the spider's built-in URL).",
    )
    parser.add_argument(
        "--max-pages", "-p",
        type=int,
        default=None,
        help="Optional cap on how many listing pages to crawl (useful for a quick test run).",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    settings = get_project_settings()
    process = CrawlerProcess(settings)

    spider_kwargs = {}
    if args.start_url:
        spider_kwargs["start_url"] = args.start_url
    if args.max_pages:
        spider_kwargs["max_pages"] = args.max_pages

    process.crawl(WhiskySpider, **spider_kwargs)
    process.start()


if __name__ == "__main__":
    main()

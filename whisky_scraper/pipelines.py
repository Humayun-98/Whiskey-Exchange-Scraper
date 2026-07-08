"""
pipelines.py

Every scraped item passes through these pipelines in order (priority is
set in settings.py):

    1. ValidationPipeline    - drops items missing required fields
    2. DeduplicationPipeline - drops items we've already seen this run
    3. TimestampPipeline     - stamps each item with when it was scraped
    4. CsvExportPipeline     - writes every surviving item to a CSV file

Keeping each concern in its own small pipeline (rather than one big
"do everything" pipeline) makes each piece independently testable.
"""

import csv
import os
from datetime import datetime, timezone

from scrapy.exceptions import DropItem

REQUIRED_FIELDS = ["name", "product_url", "price"]


class ValidationPipeline:
    """Drops any item missing a required field - no point saving a
    'product' with no name, URL, or price."""

    def process_item(self, item, spider):
        missing = [f for f in REQUIRED_FIELDS if not item.get(f)]
        if missing:
            raise DropItem(f"Missing required field(s) {missing} in {item}")
        return item


class DeduplicationPipeline:
    """
    Drops items we've already seen in this run, keyed by product_url.
    Category listing pages can legitimately link to the same product
    more than once (e.g. it appears in two categories), so this keeps
    the final dataset clean.
    """

    def __init__(self):
        self.seen_urls = set()

    def process_item(self, item, spider):
        url = item.get("product_url")
        if url in self.seen_urls:
            raise DropItem(f"Duplicate product filtered: {url}")
        self.seen_urls.add(url)
        return item


class TimestampPipeline:
    """Stamps every item with the UTC time it was scraped."""

    def process_item(self, item, spider):
        item["scraped_at"] = datetime.now(timezone.utc).isoformat()
        return item


class CsvExportPipeline:
    """
    Writes every item that survives the pipeline chain to a CSV file.
    This is a custom pipeline (rather than relying solely on Scrapy's
    built-in FEEDS export) so field order and formatting are fully
    controlled, and so the write logic is directly unit-testable.
    """

    FIELDNAMES = [
        "name", "distillery", "price", "currency", "availability",
        "abv", "volume_cl", "region", "whisky_type", "rating",
        "review_count", "image_url", "product_url", "scraped_at",
    ]

    def __init__(self, output_path="data/output/products.csv"):
        self.output_path = output_path
        self._file = None
        self._writer = None

    @classmethod
    def from_crawler(cls, crawler):
        output_path = crawler.settings.get("CSV_OUTPUT_PATH", "data/output/products.csv")
        return cls(output_path=output_path)

    def open_spider(self, spider):
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        file_exists = os.path.exists(self.output_path)
        self._file = open(self.output_path, "a", newline="", encoding="utf-8")
        self._writer = csv.DictWriter(self._file, fieldnames=self.FIELDNAMES)
        if not file_exists:
            self._writer.writeheader()

    def close_spider(self, spider):
        if self._file:
            self._file.close()

    def process_item(self, item, spider):
        row = {field: item.get(field, "") for field in self.FIELDNAMES}
        self._writer.writerow(row)
        return item

import csv
import os
import shutil
import tempfile
import unittest

from scrapy.exceptions import DropItem

from whisky_scraper.items import WhiskyProductItem
from whisky_scraper.pipelines import (
    ValidationPipeline,
    DeduplicationPipeline,
    TimestampPipeline,
    CsvExportPipeline,
)


def make_item(**overrides):
    defaults = {
        "name": "Sample Single Malt",
        "product_url": "https://example.com/p/1",
        "price": 45.99,
        "currency": "£",
        "availability": "in_stock",
        "abv": 40.0,
        "volume_cl": 70.0,
        "region": "Speyside",
        "whisky_type": "Single Malt",
        "rating": 4.5,
        "review_count": 128,
        "image_url": "https://example.com/img.jpg",
    }
    defaults.update(overrides)
    return WhiskyProductItem(**defaults)


class TestValidationPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = ValidationPipeline()

    def test_valid_item_passes_through(self):
        item = make_item()
        result = self.pipeline.process_item(item, spider=None)
        self.assertEqual(result, item)

    def test_missing_name_is_dropped(self):
        item = make_item(name=None)
        with self.assertRaises(DropItem):
            self.pipeline.process_item(item, spider=None)

    def test_missing_price_is_dropped(self):
        item = make_item(price=None)
        with self.assertRaises(DropItem):
            self.pipeline.process_item(item, spider=None)

    def test_missing_product_url_is_dropped(self):
        item = make_item(product_url=None)
        with self.assertRaises(DropItem):
            self.pipeline.process_item(item, spider=None)


class TestDeduplicationPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = DeduplicationPipeline()

    def test_first_occurrence_passes(self):
        item = make_item(product_url="https://example.com/p/1")
        result = self.pipeline.process_item(item, spider=None)
        self.assertEqual(result, item)

    def test_duplicate_url_is_dropped(self):
        item1 = make_item(product_url="https://example.com/p/1")
        item2 = make_item(product_url="https://example.com/p/1")
        self.pipeline.process_item(item1, spider=None)
        with self.assertRaises(DropItem):
            self.pipeline.process_item(item2, spider=None)

    def test_different_urls_both_pass(self):
        item1 = make_item(product_url="https://example.com/p/1")
        item2 = make_item(product_url="https://example.com/p/2")
        self.pipeline.process_item(item1, spider=None)
        result2 = self.pipeline.process_item(item2, spider=None)
        self.assertEqual(result2, item2)


class TestTimestampPipeline(unittest.TestCase):

    def test_adds_scraped_at_field(self):
        pipeline = TimestampPipeline()
        item = make_item()
        self.assertNotIn("scraped_at", item)
        result = pipeline.process_item(item, spider=None)
        self.assertIn("scraped_at", result)
        self.assertTrue(result["scraped_at"].endswith("+00:00") or "T" in result["scraped_at"])


class TestCsvExportPipeline(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.output_path = os.path.join(self.tmp_dir, "products.csv")
        self.pipeline = CsvExportPipeline(output_path=self.output_path)

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_creates_file_with_header_on_open(self):
        self.pipeline.open_spider(spider=None)
        self.pipeline.close_spider(spider=None)
        self.assertTrue(os.path.exists(self.output_path))
        with open(self.output_path) as f:
            header = f.readline().strip().split(",")
        self.assertIn("name", header)
        self.assertIn("product_url", header)

    def test_writes_item_row(self):
        self.pipeline.open_spider(spider=None)
        item = make_item(scraped_at="2026-07-08T00:00:00+00:00")
        item["scraped_at"] = "2026-07-08T00:00:00+00:00"
        self.pipeline.process_item(item, spider=None)
        self.pipeline.close_spider(spider=None)

        with open(self.output_path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "Sample Single Malt")
        self.assertEqual(rows[0]["product_url"], "https://example.com/p/1")

    def test_does_not_duplicate_header_on_append(self):
        # Simulate the pipeline being opened twice against the same file
        # (e.g. two separate spider runs appending to the same CSV).
        self.pipeline.open_spider(spider=None)
        self.pipeline.close_spider(spider=None)

        second_pipeline = CsvExportPipeline(output_path=self.output_path)
        second_pipeline.open_spider(spider=None)
        second_pipeline.close_spider(spider=None)

        with open(self.output_path) as f:
            lines = f.readlines()
        header_lines = [l for l in lines if l.startswith("name,")]
        self.assertEqual(len(header_lines), 1)


if __name__ == "__main__":
    unittest.main()

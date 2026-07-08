import os
import unittest

from scrapy.http import HtmlResponse, Request

from whisky_scraper.spiders.whisky_spider import WhiskySpider

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def load_fixture_response(filename, url="https://www.thewhiskyexchange.com/c/49/scotch-whisky"):
    """Builds a Scrapy HtmlResponse from a saved fixture file, so we can
    run the spider's parse methods against it exactly like a real
    downloaded page - without ever hitting the network."""
    path = os.path.join(FIXTURES_DIR, filename)
    with open(path, "rb") as f:
        body = f.read()
    request = Request(url=url)
    return HtmlResponse(url=url, request=request, body=body, encoding="utf-8")


class TestParseListingPage(unittest.TestCase):

    def setUp(self):
        self.spider = WhiskySpider()

    def test_extracts_all_product_links(self):
        response = load_fixture_response("sample_listing_page.html")
        results = list(self.spider.parse(response))

        # 3 product requests + 1 pagination request = 4 total
        product_requests = [r for r in results if "/p/" in r.url]
        self.assertEqual(len(product_requests), 3)

    def test_product_requests_use_playwright(self):
        response = load_fixture_response("sample_listing_page.html")
        results = list(self.spider.parse(response))
        product_requests = [r for r in results if "/p/" in r.url]
        for req in product_requests:
            self.assertTrue(req.meta.get("playwright"))

    def test_follows_pagination_link(self):
        response = load_fixture_response("sample_listing_page.html")
        results = list(self.spider.parse(response))
        pagination_requests = [r for r in results if "page=2" in r.url]
        self.assertEqual(len(pagination_requests), 1)

    def test_no_pagination_request_on_last_page(self):
        response = load_fixture_response("sample_listing_page_last.html")
        results = list(self.spider.parse(response))
        pagination_requests = [r for r in results if "page=" in r.url]
        self.assertEqual(len(pagination_requests), 0)

    def test_respects_max_pages_limit(self):
        spider = WhiskySpider(max_pages=1)
        response = load_fixture_response("sample_listing_page.html")
        results = list(spider.parse(response))
        pagination_requests = [r for r in results if "page=2" in r.url]
        # max_pages=1 means we should NOT follow to a second page
        self.assertEqual(len(pagination_requests), 0)


class TestParseProductPage(unittest.TestCase):

    def setUp(self):
        self.spider = WhiskySpider()

    def test_extracts_complete_item_from_in_stock_product(self):
        response = load_fixture_response(
            "sample_product_page.html",
            url="https://www.thewhiskyexchange.com/p/1234/sample-single-malt",
        )
        items = list(self.spider.parse_product(response))
        self.assertEqual(len(items), 1)

        item = items[0]
        self.assertEqual(item["name"], "Sample Single Malt 12 Year Old")
        self.assertEqual(item["distillery"], "Sample Distillery")
        self.assertEqual(item["price"], 45.99)
        self.assertEqual(item["currency"], "£")
        self.assertEqual(item["availability"], "in_stock")
        self.assertEqual(item["abv"], 40.0)
        self.assertEqual(item["volume_cl"], 70.0)
        self.assertEqual(item["region"], "Speyside")
        self.assertEqual(item["whisky_type"], "Single Malt")
        self.assertEqual(item["rating"], 4.5)
        self.assertEqual(item["review_count"], 128)
        self.assertEqual(item["product_url"], "https://www.thewhiskyexchange.com/p/1234/sample-single-malt")

    def test_extracts_out_of_stock_product_with_alternate_units(self):
        response = load_fixture_response(
            "sample_product_page_out_of_stock.html",
            url="https://www.thewhiskyexchange.com/p/9012/sample-bourbon",
        )
        items = list(self.spider.parse_product(response))
        item = items[0]

        self.assertEqual(item["name"], "Sample Bourbon Small Batch")  # whitespace stripped
        self.assertEqual(item["price"], 38.50)
        self.assertEqual(item["currency"], "$")
        self.assertEqual(item["availability"], "out_of_stock")
        self.assertEqual(item["volume_cl"], 75.0)  # 750ml converted to cl
        self.assertEqual(item["review_count"], 56)


if __name__ == "__main__":
    unittest.main()

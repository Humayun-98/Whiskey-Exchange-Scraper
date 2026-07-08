"""
whisky_spider.py

Crawls a whisky retailer's category/listing pages, follows pagination,
and visits each product page to extract structured data.

Playwright is used on product pages because prices, stock status, and
ratings on many e-commerce sites are injected client-side after the
initial HTML loads - a plain requests/Scrapy download would miss them.
Listing pages are fetched without Playwright since they're typically
server-rendered and just need pagination links + product URLs.

NOTE: The CSS selectors below (".product-card", ".product-price", etc.)
are written to match a *typical* e-commerce product listing/detail page
structure. Real sites change their markup over time, so these should be
verified and adjusted against the live site's current HTML before
running this spider for real - inspect the page in your browser's dev
tools and update the selectors in `parse` and `parse_product` accordingly.
"""

import scrapy

from whisky_scraper.loaders import WhiskyProductLoader


class WhiskySpider(scrapy.Spider):
    name = "whisky_spider"
    allowed_domains = ["thewhiskyexchange.com"]

    # Overridable via: scrapy crawl whisky_spider -a start_url="https://..."
    start_url = "https://www.thewhiskyexchange.com/c/49/scotch-whisky"

    custom_settings = {
        "CSV_OUTPUT_PATH": "data/output/products.csv",
    }

    def __init__(self, start_url=None, max_pages=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if start_url:
            self.start_url = start_url
        # Optional safety valve so a test run doesn't crawl an entire
        # catalogue by accident.
        self.max_pages = int(max_pages) if max_pages else None
        self._pages_crawled = 0

    def start_requests(self):
        yield scrapy.Request(
            url=self.start_url,
            callback=self.parse,
            meta={"page_number": 1},
        )

    def parse(self, response):
        """Parses a category listing page: extracts product links and follows pagination."""
        self._pages_crawled += 1

        product_links = response.css("a.product-card__link::attr(href)").getall()
        for link in product_links:
            product_url = response.urljoin(link)
            yield scrapy.Request(
                url=product_url,
                callback=self.parse_product,
                meta={"playwright": True},
            )

        if self.max_pages and self._pages_crawled >= self.max_pages:
            return

        next_page = response.css("a.pagination__next::attr(href)").get()
        if next_page:
            yield scrapy.Request(
                url=response.urljoin(next_page),
                callback=self.parse,
                meta={"page_number": response.meta.get("page_number", 1) + 1},
            )

    def parse_product(self, response):
        """Parses an individual product page into a WhiskyProductItem."""
        loader = WhiskyProductLoader(response=response)

        loader.add_css("name", "h1.product-main__name::text")
        loader.add_css("distillery", ".product-main__distillery::text")

        loader.add_css("price", ".product-action__price::text")
        loader.add_css("currency", ".product-action__price::text")
        loader.add_css("availability", ".product-action__stock::text")

        loader.add_css("abv", ".product-main__abv::text")
        loader.add_css("volume_cl", ".product-main__volume::text")
        loader.add_css("region", ".product-main__region::text")
        loader.add_css("whisky_type", ".product-main__type::text")

        loader.add_css("rating", ".product-main__rating::attr(data-rating)")
        loader.add_css("review_count", ".product-main__review-count::text")

        loader.add_css("image_url", ".product-main__image img::attr(src)")
        loader.add_value("product_url", response.url)

        yield loader.load_item()

"""
items.py

Defines the structured data shape for every scraped product. Using a
Scrapy Item (rather than plain dicts) means every field is explicit,
and ItemLoaders can attach cleaning logic per-field before the item
ever reaches the pipelines.
"""

import scrapy


class WhiskyProductItem(scrapy.Item):
    # Core identifying fields
    name = scrapy.Field()
    product_url = scrapy.Field()
    distillery = scrapy.Field()

    # Commercial fields
    price = scrapy.Field()
    currency = scrapy.Field()
    availability = scrapy.Field()

    # Product characteristics
    abv = scrapy.Field()               # Alcohol by volume, as a float percentage
    volume_cl = scrapy.Field()         # Bottle volume in centilitres
    region = scrapy.Field()
    whisky_type = scrapy.Field()       # e.g. Single Malt, Blended, Bourbon

    # Social proof
    rating = scrapy.Field()
    review_count = scrapy.Field()

    # Media
    image_url = scrapy.Field()

    # Metadata added by the pipeline, not the spider
    scraped_at = scrapy.Field()

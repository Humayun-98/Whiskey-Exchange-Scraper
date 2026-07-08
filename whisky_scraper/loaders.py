"""
loaders.py

The ItemLoader is where raw, messy scraped strings get turned into
clean, typed values before they become a WhiskyProductItem. Keeping
this logic here (instead of scattered inside the spider) makes it
independently testable and reusable across multiple spiders if the
project grows to scrape more than one site.
"""

import re

from itemloaders.processors import MapCompose, TakeFirst, Join
from scrapy.loader import ItemLoader

from whisky_scraper.items import WhiskyProductItem


def strip_text(value: str) -> str:
    return value.strip() if value else value


def parse_price(value: str):
    """Turns '£45.99', '45.99', or '  £ 45.99 ' into 45.99 (float)."""
    if not value:
        return None
    match = re.search(r"[\d,]+\.?\d*", value.replace(",", ""))
    return float(match.group()) if match else None


def extract_currency_symbol(value: str):
    """Pulls a currency symbol like '£' or '$' out of a raw price string."""
    if not value:
        return None
    match = re.search(r"[£$€]", value)
    return match.group() if match else None


def parse_abv(value: str):
    """Turns '40% ABV' or '40%' or '40' into 40.0 (float)."""
    if not value:
        return None
    match = re.search(r"(\d+(\.\d+)?)\s*%", value)
    if match:
        return float(match.group(1))
    match = re.search(r"(\d+(\.\d+)?)", value)
    return float(match.group(1)) if match else None


def parse_volume_cl(value: str):
    """
    Turns '70cl', '700ml', or '1L' into a centilitre float.
    Most UK spirits retailers list volume in cl, but this handles the
    common alternative units too, since product pages aren't always consistent.
    """
    if not value:
        return None
    value = value.lower().replace(" ", "")

    cl_match = re.search(r"(\d+(\.\d+)?)cl", value)
    if cl_match:
        return float(cl_match.group(1))

    ml_match = re.search(r"(\d+(\.\d+)?)ml", value)
    if ml_match:
        return round(float(ml_match.group(1)) / 10, 2)

    l_match = re.search(r"(\d+(\.\d+)?)l\b", value)
    if l_match:
        return round(float(l_match.group(1)) * 100, 2)

    return None


def parse_rating(value: str):
    """Turns '4.5 out of 5' or '4.5/5' into 4.5 (float)."""
    if not value:
        return None
    match = re.search(r"(\d+(\.\d+)?)", value)
    return float(match.group(1)) if match else None


def parse_review_count(value: str):
    """Turns '(123 reviews)' or '123 Reviews' into 123 (int)."""
    if not value:
        return None
    match = re.search(r"(\d+)", value.replace(",", ""))
    return int(match.group(1)) if match else None


def normalize_availability(value: str):
    """Buckets messy availability text into a small set of consistent labels."""
    if not value:
        return "unknown"
    value = value.strip().lower()
    if "out of stock" in value or "sold out" in value or "unavailable" in value:
        return "out_of_stock"
    if "in stock" in value or "available" in value:
        return "in_stock"
    if "pre-order" in value or "preorder" in value:
        return "pre_order"
    return "unknown"


class WhiskyProductLoader(ItemLoader):
    """
    ItemLoader for WhiskyProductItem. Each field has an "in" processor
    (cleans each individual scraped value) and the loader's default
    "out" processor (TakeFirst) keeps just the first cleaned value,
    since most fields only ever have one relevant match on the page.
    """

    default_item_class = WhiskyProductItem
    default_output_processor = TakeFirst()

    name_in = MapCompose(strip_text)
    distillery_in = MapCompose(strip_text)

    price_in = MapCompose(parse_price)
    currency_in = MapCompose(extract_currency_symbol)
    availability_in = MapCompose(normalize_availability)

    abv_in = MapCompose(parse_abv)
    volume_cl_in = MapCompose(parse_volume_cl)
    region_in = MapCompose(strip_text)
    whisky_type_in = MapCompose(strip_text)

    rating_in = MapCompose(parse_rating)
    review_count_in = MapCompose(parse_review_count)

    image_url_in = MapCompose(strip_text)
    product_url_in = MapCompose(strip_text)

import unittest

from whisky_scraper.loaders import (
    parse_price,
    extract_currency_symbol,
    parse_abv,
    parse_volume_cl,
    parse_rating,
    parse_review_count,
    normalize_availability,
    strip_text,
)


class TestParsePrice(unittest.TestCase):

    def test_price_with_pound_symbol(self):
        self.assertEqual(parse_price("£45.99"), 45.99)

    def test_price_with_extra_whitespace(self):
        self.assertEqual(parse_price("  £ 45.99 "), 45.99)

    def test_price_with_thousands_comma(self):
        self.assertEqual(parse_price("£1,250.00"), 1250.00)

    def test_price_plain_number(self):
        self.assertEqual(parse_price("45.99"), 45.99)

    def test_price_empty_string_returns_none(self):
        self.assertIsNone(parse_price(""))

    def test_price_none_returns_none(self):
        self.assertIsNone(parse_price(None))


class TestExtractCurrencySymbol(unittest.TestCase):

    def test_pound_symbol(self):
        self.assertEqual(extract_currency_symbol("£45.99"), "£")

    def test_dollar_symbol(self):
        self.assertEqual(extract_currency_symbol("$38.50"), "$")

    def test_euro_symbol(self):
        self.assertEqual(extract_currency_symbol("€40.00"), "€")

    def test_no_symbol_returns_none(self):
        self.assertIsNone(extract_currency_symbol("45.99"))


class TestParseAbv(unittest.TestCase):

    def test_abv_with_percent_and_label(self):
        self.assertEqual(parse_abv("40% ABV"), 40.0)

    def test_abv_with_percent_only(self):
        self.assertEqual(parse_abv("45%"), 45.0)

    def test_abv_decimal(self):
        self.assertEqual(parse_abv("43.5%"), 43.5)

    def test_abv_plain_number_no_percent(self):
        self.assertEqual(parse_abv("40"), 40.0)

    def test_abv_none_returns_none(self):
        self.assertIsNone(parse_abv(None))


class TestParseVolumeCl(unittest.TestCase):

    def test_volume_in_cl(self):
        self.assertEqual(parse_volume_cl("70cl"), 70.0)

    def test_volume_in_ml_converts_to_cl(self):
        self.assertEqual(parse_volume_cl("750ml"), 75.0)

    def test_volume_in_liters_converts_to_cl(self):
        self.assertEqual(parse_volume_cl("1L"), 100.0)

    def test_volume_with_space(self):
        self.assertEqual(parse_volume_cl("70 cl"), 70.0)

    def test_volume_none_returns_none(self):
        self.assertIsNone(parse_volume_cl(None))

    def test_volume_unparseable_returns_none(self):
        self.assertIsNone(parse_volume_cl("a lot"))


class TestParseRating(unittest.TestCase):

    def test_rating_out_of_5_format(self):
        self.assertEqual(parse_rating("4.5 out of 5"), 4.5)

    def test_rating_slash_format(self):
        self.assertEqual(parse_rating("4.5/5"), 4.5)

    def test_rating_none_returns_none(self):
        self.assertIsNone(parse_rating(None))


class TestParseReviewCount(unittest.TestCase):

    def test_review_count_with_parens(self):
        self.assertEqual(parse_review_count("(128 reviews)"), 128)

    def test_review_count_with_label_first(self):
        self.assertEqual(parse_review_count("56 Reviews"), 56)

    def test_review_count_with_comma(self):
        self.assertEqual(parse_review_count("1,024 reviews"), 1024)

    def test_review_count_none_returns_none(self):
        self.assertIsNone(parse_review_count(None))


class TestNormalizeAvailability(unittest.TestCase):

    def test_in_stock_variants(self):
        self.assertEqual(normalize_availability("In Stock"), "in_stock")
        self.assertEqual(normalize_availability("available now"), "in_stock")

    def test_out_of_stock_variants(self):
        self.assertEqual(normalize_availability("Out of Stock"), "out_of_stock")
        self.assertEqual(normalize_availability("Sold Out"), "out_of_stock")

    def test_pre_order_variant(self):
        self.assertEqual(normalize_availability("Pre-Order"), "pre_order")

    def test_unknown_text_returns_unknown(self):
        self.assertEqual(normalize_availability("something weird"), "unknown")

    def test_empty_string_returns_unknown(self):
        self.assertEqual(normalize_availability(""), "unknown")


class TestStripText(unittest.TestCase):

    def test_strips_leading_and_trailing_whitespace(self):
        self.assertEqual(strip_text("  Sample Bourbon  "), "Sample Bourbon")

    def test_empty_string_passthrough(self):
        self.assertEqual(strip_text(""), "")

    def test_none_passthrough(self):
        self.assertIsNone(strip_text(None))


if __name__ == "__main__":
    unittest.main()

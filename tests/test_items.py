import unittest

from whisky_scraper.items import WhiskyProductItem


class TestWhiskyProductItem(unittest.TestCase):

    def test_can_set_and_get_known_fields(self):
        item = WhiskyProductItem()
        item["name"] = "Sample Single Malt"
        item["price"] = 45.99
        self.assertEqual(item["name"], "Sample Single Malt")
        self.assertEqual(item["price"], 45.99)

    def test_all_expected_fields_are_defined(self):
        expected_fields = {
            "name", "product_url", "distillery", "price", "currency",
            "availability", "abv", "volume_cl", "region", "whisky_type",
            "rating", "review_count", "image_url", "scraped_at",
        }
        self.assertEqual(set(WhiskyProductItem.fields.keys()), expected_fields)

    def test_setting_unknown_field_raises_key_error(self):
        item = WhiskyProductItem()
        with self.assertRaises(KeyError):
            item["not_a_real_field"] = "value"


if __name__ == "__main__":
    unittest.main()

import unittest

from kleinanzeigen_mcp.urls import fix_location_url


class FixLocationUrlTests(unittest.TestCase):
    def test_keyword_place_radius(self) -> None:
        upstream = {"category_slug": "s-braunschweig", "subcategory": "thinkpad-t14", "path_keyword": "k0l2448r20"}
        fixed = fix_location_url("https://www.kleinanzeigen.de/s-braunschweig/thinkpad-t14/k0l2448r20", upstream)
        self.assertEqual(fixed, {"path_keyword": "thinkpad t14", "location": "braunschweig", "radius": 20})

    def test_price_segment_is_kept_and_skipped(self) -> None:
        upstream = {"category_slug": "s-braunschweig", "min_price": 100, "max_price": 400, "path_keyword": "k0l2448r20"}
        fixed = fix_location_url(
            "https://www.kleinanzeigen.de/s-braunschweig/preis:100:400/thinkpad-t14/k0l2448r20", upstream
        )
        self.assertEqual(fixed["path_keyword"], "thinkpad t14")
        self.assertEqual(fixed["location"], "braunschweig")
        self.assertEqual((fixed["min_price"], fixed["max_price"]), (100, 400))

    def test_category_place_without_keyword(self) -> None:
        upstream = {"category_slug": "s-fahrraeder", "subcategory": "braunschweig", "category_id": 217}
        fixed = fix_location_url("https://www.kleinanzeigen.de/s-fahrraeder/braunschweig/c217l2448r10", upstream)
        self.assertEqual(
            fixed, {"category_id": 217, "location": "braunschweig", "category_slug": "s-fahrraeder", "radius": 10}
        )

    def test_attribute_filter_segments_are_not_the_place(self) -> None:
        fixed = fix_location_url(
            "https://www.kleinanzeigen.de/s-braunschweig/anbieter:privat/thinkpad-t14/k0l2448r20", {}
        )
        self.assertEqual((fixed["location"], fixed["path_keyword"]), ("braunschweig", "thinkpad t14"))
        fixed = fix_location_url(
            "https://www.kleinanzeigen.de/s-wohnung-mieten/braunschweig/anbieter:privat/anzeige:angebote/c203l2448r10",
            {},
        )
        self.assertEqual((fixed["location"], fixed["category_slug"]), ("braunschweig", "s-wohnung-mieten"))

    def test_url_without_location_code_is_untouched(self) -> None:
        upstream = {"query": "fahrrad"}
        self.assertIs(fix_location_url("https://www.kleinanzeigen.de/s-seite:1?keywords=fahrrad", upstream), upstream)


if __name__ == "__main__":
    unittest.main()

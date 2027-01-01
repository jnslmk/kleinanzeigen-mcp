"""Offline check of patches/ against saved result-card markup.

Needs the patched upstream checkout and Chromium, so it runs inside the built
image (see .github/workflows/build.yml), not in the plain unit-test job.
"""

import unittest
from datetime import date, timedelta
from pathlib import Path

from playwright.async_api import async_playwright
from scrapers.inserate_ultra_optimized import UltraOptimizedScraper

PAGE = Path(__file__).with_name("search_results.html")


class SearchResultFieldTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch()
            page = await browser.new_page()
            await page.route("**/*", lambda route: route.abort())
            await page.set_content(PAGE.read_text(encoding="utf-8"))
            # Extraction needs no browser pool, so skip the constructor.
            scraper = UltraOptimizedScraper.__new__(UltraOptimizedScraper)
            listings = await scraper.extract_ads_optimized(page)
            await browser.close()
        self.listings = {listing["adid"]: listing for listing in listings}

    def test_nearby_filler_is_excluded(self) -> None:
        self.assertEqual(
            set(self.listings), {"1000000001", "1000000002", "1000000004"}
        )

    def test_price(self) -> None:
        self.assertEqual(self.listings["1000000001"]["price"], "1250")
        self.assertEqual(self.listings["1000000002"]["price"], "80")

    def test_description(self) -> None:
        self.assertEqual(
            self.listings["1000000001"]["description"],
            "Volle Beschreibung aus den strukturierten Daten.\nZweite Zeile.",
        )
        self.assertEqual(
            self.listings["1000000002"]["description"], "Beschreibung nur auf der Karte."
        )

    def test_date(self) -> None:
        yesterday = date.today() - timedelta(days=1)
        self.assertEqual(
            self.listings["1000000001"]["published_at"], f"{yesterday.isoformat()}T19:50:00"
        )
        self.assertEqual(self.listings["1000000002"]["published_at"], "2026-04-26T00:00:00")

    def test_top_ad_date_from_astro_preview(self) -> None:
        top_ad = self.listings["1000000004"]
        self.assertEqual(top_ad["published_at"], "2026-05-01T00:00:00")
        self.assertTrue(top_ad["is_top_ad"])
        self.assertFalse(self.listings["1000000001"]["is_top_ad"])


if __name__ == "__main__":
    unittest.main()

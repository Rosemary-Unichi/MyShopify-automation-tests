import re

import pytest
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class CatalogPage(BasePage):
    path = "/collections/all"

    def wait_until_stable(self):
        expect(self.page.get_by_role("link", name="Grey jacket").first).to_be_visible()
        # Scroll down so lazy images load, then return to the top
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_function(
            "() => [...document.images].every(img => img.complete)")
        self.page.evaluate("document.fonts.ready")
        self.page.evaluate("window.scrollTo(0, 0)")


@pytest.mark.visual
def test_ms002_catalog_looks_unchanged(page: Page, assert_screenshot):
    catalog = CatalogPage(page).open()
    catalog.wait_until_stable()
    assert_screenshot(
        page, "catalog",
        # Hide parts that change for reasons unrelated to layout
        mask=[page.locator("iframe"),
              page.get_by_role("link", name=re.compile("my cart", re.I))])

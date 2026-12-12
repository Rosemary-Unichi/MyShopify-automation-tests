import pytest
from playwright.sync_api import Page


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        response = self.page.goto(self.path)
        if response and response.status in (403, 429):
            pytest.skip(f"Store blocked the automated browser (HTTP {response.status})")
        return self

    def skip_if_challenged(self):
        # Shopify sometimes shows a CAPTCHA to robots. Do not try to bypass it.
        if "/challenge" in self.page.url:
            pytest.skip("Shopify showed a CAPTCHA; verify this case manually")

import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    def _card_field(self, frame, field):
        return self.page.frame_locator(f"iframe[name^='card-fields-{frame}']").locator(
            f"input[name='{field}']")

    def choose_country(self, name):
        country = self.page.get_by_label(re.compile("country", re.I)).first
        state = self.page.get_by_label(re.compile("^state", re.I)).first
        for attempt in range(3):
            country.select_option(label=name)
            try:
                expect(state).to_be_visible(timeout=5_000)
                return
            except AssertionError:
                if attempt == 2:
                    raise

    def fill_delivery(self, email, first, last, address, city, state):
        p = self.page
        p.get_by_label(re.compile("^email", re.I)).first.fill(email)
        self.choose_country("Nigeria")
        p.get_by_label(re.compile("first name", re.I)).first.fill(first)
        p.get_by_label(re.compile("last name", re.I)).first.fill(last)
        p.get_by_label(re.compile("^address", re.I)).first.fill(address)
        p.get_by_label(re.compile("^city", re.I)).first.fill(city)
        p.get_by_label(re.compile("^state", re.I)).first.select_option(label=state)

    def fill_test_card(self):
        # "1" is Shopify's test-gateway card. Never put a real card here.
        self._card_field("number", "number").fill("1")
        self._card_field("expiry", "expiry").press_sequentially ("1230", delay=100)
        self._card_field("verification_value", "verification_value").fill("234")
        self._card_field("name", "name").fill("adamarcus")

    def pay(self):
        self.page.get_by_role("button", name=re.compile("pay now", re.I)).click()

    def expect_confirmation(self):
        expect(self.page.get_by_text(
            re.compile("thank you|order is confirmed", re.I)).first
        ).to_be_visible(timeout=45_000)
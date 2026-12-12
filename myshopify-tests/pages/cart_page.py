import re

from pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart"

    def __init__(self, page):
        super().__init__(page)
        self.empty_message = page.get_by_text(
            re.compile("cart is (currently )?empty", re.I)).filter(visible=True)
        self.checkout_button = page.locator("form[action*='/cart']").get_by_role(
            "button", name=re.compile("check ?out", re.I))

    def item(self, name):
        # Role locators ignore hidden elements
        return self.page.get_by_role("heading", name=name).first

    def item_count(self):
        return self.page.request.get("/cart.js").json()["item_count"]

    def remove_first_item(self):
        self.page.get_by_role("link", name="x", exact=True).first.click()

    def checkout(self):
        self.checkout_button.first.click()
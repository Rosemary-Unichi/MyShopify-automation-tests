import re

from pages.base_page import BasePage


class ProductPage(BasePage):
    def __init__(self, page, handle):
        super().__init__(page)
        self.path = f"/products/{handle}"
        self.add_button = page.get_by_role("button", name=re.compile("add to cart", re.I))
        self.sold_out_button = page.get_by_role("button", name=re.compile("sold out", re.I))

    def heading(self, name):
        return self.page.get_by_role("heading", name=name).first

    def add_to_cart(self):
        # Wait for the store to confirm the add, instead of sleeping
        with self.page.expect_response(lambda r: "/cart/add" in r.url) as info:
            self.add_button.click()
        assert info.value.status < 400, "Add to cart request failed"

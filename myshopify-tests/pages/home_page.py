from pages.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    def search(self, term):
        box = self.page.locator("input[name='q']").first
        box.fill(term)
        box.press("Enter")

    def product_link(self, name):
        return self.page.get_by_role("link", name=name).first

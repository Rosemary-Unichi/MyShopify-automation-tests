from playwright.sync_api import Page, expect

from pages.home_page import HomePage
from pages.product_page import ProductPage


def test_def01_product_has_real_description(page: Page):
    product = ProductPage(page, "bronze-sandals").open()
    expect(product.heading("Bronze sandals")).to_be_visible()
    expect(page.get_by_text(
        "This area is populated by the product description")).to_have_count(0)


def test_broken_search_input(page: Page):
    home = HomePage(page).open()
    home.search("zzzzzz")  # deliberately wrong: should have been "jacket"
    expect(home.product_link("Grey jacket")).to_be_visible()
import os
import re

from playwright.sync_api import Page, expect

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_page import ProductPage

EMAIL = os.getenv("MS_EMAIL", "qa.tester@example.com")


def add_sandals(page):
    product = ProductPage(page, "bronze-sandals").open()
    product.add_to_cart()
    return CartPage(page).open()


def test_ms001_homepage_loads(page: Page):
    home = HomePage(page).open()
    expect(page).to_have_title(re.compile("sauce demo", re.I))
    expect(home.product_link("Grey jacket")).to_be_visible()


def test_ms003_search_valid_name(page: Page):
    home = HomePage(page).open()
    home.search("jacket")
    expect(page).to_have_url(re.compile(r"/search\?.*q=jacket"))
    expect(home.product_link("Grey jacket")).to_be_visible()
    expect(home.product_link("Noir jacket")).to_be_visible()


def test_ms021_guest_purchase_happy_path(page: Page):
    home = HomePage(page).open()
    page.get_by_role("link", name="Catalog").first.click()
    expect(page).to_have_url(re.compile("/collections/all"))
    home.product_link("Bronze sandals").click()

    product = ProductPage(page, "bronze-sandals")
    expect(product.heading("Bronze sandals")).to_be_visible()
    product.add_to_cart()

    cart = CartPage(page).open()
    expect(cart.item("Bronze sandals")).to_be_visible()
    assert cart.item_count() == 1
    cart.checkout()

    checkout = CheckoutPage(page)
    expect(page).to_have_url(re.compile("checkout"), timeout=30_000)
    checkout.skip_if_challenged()
    checkout.fill_delivery(EMAIL, "Ada", "Marcus", "Orji", "Owerri", "Imo")
    checkout.fill_test_card()
    checkout.pay()
    checkout.expect_confirmation()


def test_ms007_remove_item(page: Page):
    cart = add_sandals(page)
    expect(cart.item("Bronze sandals")).to_be_visible()
    cart.remove_first_item()
    expect(cart.empty_message.first).to_be_visible()


def test_ms011_search_no_match(page: Page):
    home = HomePage(page).open()
    home.search("books")
    expect(page).to_have_url(re.compile(r"/search\?.*q=books"))
    expect(page.get_by_text(
        re.compile("no results?|did not match", re.I)).first).to_be_visible()


def test_ms013_invalid_password(page: Page):
    login = LoginPage(page).open()
    login.login(EMAIL, "wrong-password-123")
    expect(login.error).to_be_visible()
    expect(page).to_have_url(re.compile("/account/login"))


def test_ms017_empty_password(page: Page):
    login = LoginPage(page).open()
    login.login(EMAIL, "")
    expect(login.error).to_be_visible()
    expect(page).to_have_url(re.compile("/account/login"))


def test_ms019_sold_out_item(page: Page):
    product = ProductPage(page, "brown-shades").open()
    expect(product.sold_out_button).to_be_disabled()
    expect(product.add_button).to_have_count(0)

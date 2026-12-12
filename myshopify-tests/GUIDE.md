# Step-by-step guide

## 1. Install and smoke test

```bash
pip install -r requirements.txt
playwright install
python smoke.py
```
Expect the browser to open and the title to print.

**`requirements.txt`**

```text
pytest-playwright
pytest-html
Pillow
```

**`smoke.py`**

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://sauce-demo.myshopify.com/")
    print("Title:", page.title())
    browser.close()
```

## 2. Settings and shared fixtures

**`pytest.ini`**

```ini
[pytest]
testpaths = tests
pythonpath = .
base_url = https://sauce-demo.myshopify.com
addopts =
    --html=reports/report.html
    --self-contained-html
    --tracing=retain-on-failure
    --screenshot=only-on-failure
markers =
    visual: visual regression checks
```

**`conftest.py`**

```python
import pytest
from playwright.sync_api import expect

from utils.visual import compare_screenshot

expect.set_options(timeout=10_000)


def pytest_addoption(parser):
    parser.addoption("--update-baseline", action="store_true",
                     help="Save new visual baseline images")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # A fixed window size keeps screenshots comparable between runs
    return {**browser_context_args,
            "viewport": {"width": 1280, "height": 720},
            "device_scale_factor": 1}


@pytest.fixture
def assert_screenshot(request, browser_name):
    def _check(page, name, **kwargs):
        compare_screenshot(
            page, f"{name}-{browser_name}",
            update=request.config.getoption("--update-baseline"), **kwargs)
    return _check
```

## 3. Page objects

Also create empty `pages/__init__.py` and `utils/__init__.py`. If a locator fails, find the right one with `playwright codegen https://sauce-demo.myshopify.com/`.

**`pages/base_page.py`**

```python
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
```

**`pages/home_page.py`**

```python
from pages.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    def search(self, term):
        box = self.page.locator("input[name='q']").first
        box.fill(term)
        box.press("Enter")

    def product_link(self, name):
        return self.page.get_by_role("link", name=name).first
```

**`pages/login_page.py`**

```python
import re

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/account/login"

    def __init__(self, page):
        super().__init__(page)
        # Only the form that has a password box (not search or newsletter)
        self.form = page.locator("form").filter(
            has=page.locator("input[name='customer[password]']"))
        self.email = self.form.get_by_label(re.compile("email", re.I)).or_(
            self.form.locator("input[name='customer[email]']")).first
        self.password = self.form.get_by_label(re.compile("password", re.I)).or_(
            self.form.locator("input[name='customer[password]']")).first
        self.sign_in = self.form.get_by_role(
            "button", name=re.compile("sign in|log in", re.I))
        self.error = page.get_by_text(re.compile("incorrect email or password", re.I))

    def login(self, username, password):
        self.email.fill(username)
        self.password.fill(password)
        with self.page.expect_navigation():
            self.sign_in.click()
        self.skip_if_challenged()
```

**`pages/product_page.py`**

```python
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
```

**`pages/cart_page.py`**

```python
import re

from pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart"

    def __init__(self, page):
        super().__init__(page)
        self.empty_message = page.get_by_text(re.compile("cart is (currently )?empty", re.I))
        self.checkout_button = page.locator("form[action*='/cart']").get_by_role(
            "button", name=re.compile("check ?out", re.I))

    def item(self, name):
        return self.page.locator("form[action*='/cart']").get_by_text(name).first

    def item_count(self):
        return self.page.request.get("/cart.js").json()["item_count"]

    def remove_first_item(self):
        self.page.locator("a[href*='/cart/change']").first.click()

    def checkout(self):
        self.checkout_button.first.click()
```

**`pages/checkout_page.py`**

```python
import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    def _card_field(self, frame, field):
        return self.page.frame_locator(f"iframe[name^='card-fields-{frame}']").locator(
            f"input[name='{field}']")

    def fill_delivery(self, email, first, last, address, city, state):
        p = self.page
        p.get_by_label(re.compile("^email", re.I)).first.fill(email)
        p.get_by_label(re.compile("country", re.I)).first.select_option(label="Nigeria")
        p.get_by_label(re.compile("first name", re.I)).first.fill(first)
        p.get_by_label(re.compile("last name", re.I)).first.fill(last)
        p.get_by_label(re.compile("^address", re.I)).first.fill(address)
        p.get_by_label(re.compile("^city", re.I)).first.fill(city)
        p.get_by_label(re.compile("^state", re.I)).first.select_option(label=state)

    def fill_test_card(self):
        # "1" is Shopify's test-gateway card. Never put a real card here.
        self._card_field("number", "number").fill("1")
        self._card_field("expiry", "expiry").press_sequentially("02/27")
        self._card_field("verification_value", "verification_value").fill("234")
        self._card_field("name", "name").fill("adamarcus")

    def pay(self):
        self.page.get_by_role("button", name=re.compile("pay now", re.I)).click()

    def expect_confirmation(self):
        expect(self.page.get_by_text(
            re.compile("thank you|order is confirmed", re.I)).first
        ).to_be_visible(timeout=45_000)
```

## 4. Tests (auto-waiting, UI and URL assertions)

```bash
pytest tests/test_store.py -v -rs --headed
```

**`tests/test_store.py`**

```python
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
```

## 5. Visual regression check

`expect(page).to_have_screenshot()` exists only in the JavaScript/TypeScript test runner, not in Playwright for Python. This project does the same job with `page.screenshot()` and Pillow.

**`utils/visual.py`**

```python
"""Screenshot comparison. Playwright for Python has no to_have_screenshot()."""
import io
import sys
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
BASELINES = ROOT / "snapshots"
RESULTS = ROOT / "visual-results"


def compare_screenshot(page, name, update=False, mask=None,
                       pixel_tolerance=25, max_diff_ratio=0.002):
    filename = f"{name}-{sys.platform}.png"
    baseline_path = BASELINES / filename
    png = page.screenshot(full_page=True, animations="disabled",
                          caret="hide", mask=mask or [])

    if update:
        BASELINES.mkdir(exist_ok=True)
        baseline_path.write_bytes(png)
        return

    assert baseline_path.exists(), (
        f"No baseline {filename}. Create it with --update-baseline")

    expected = Image.open(baseline_path).convert("RGB")
    actual = Image.open(io.BytesIO(png)).convert("RGB")
    RESULTS.mkdir(exist_ok=True)
    actual_path = RESULTS / f"actual-{filename}"

    if expected.size != actual.size:
        actual.save(actual_path)
        raise AssertionError(
            f"Page size changed {expected.size} -> {actual.size}. See {actual_path}")

    # Largest colour difference per pixel, then count pixels above tolerance
    r, g, b = ImageChops.difference(expected, actual).split()
    biggest = ImageChops.lighter(ImageChops.lighter(r, g), b)
    changed = biggest.point(lambda v: 255 if v > pixel_tolerance else 0)
    ratio = changed.histogram()[255] / (actual.width * actual.height)

    if ratio > max_diff_ratio:
        actual.save(actual_path)
        highlighted = actual.copy()
        highlighted.paste((255, 0, 0), mask=changed)
        diff_path = RESULTS / f"diff-{filename}"
        highlighted.save(diff_path)
        raise AssertionError(
            f"{ratio:.2%} of pixels changed (limit {max_diff_ratio:.2%}). See {diff_path}")
```

**`tests/test_visual.py`**

```python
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
```

Create the baseline, open the PNG in `snapshots/` to check it looks right, then compare:

```bash
pytest tests/test_visual.py --update-baseline
pytest tests/test_visual.py
```

## 6. Run three times

**`run_three_times.py`**

```python
import subprocess
import sys

codes = []
for run in range(1, 4):
    print(f"\n===== RUN {run} of 3 =====")
    codes.append(subprocess.call(
        [sys.executable, "-m", "pytest", "-v", "-rs",
         f"--html=reports/report_run{run}.html", f"--output=test-results/run{run}"]))

print("\nExit codes (0 = all passed or skipped):", codes)
print("Compare the three reports test by test, including skips.")
sys.exit(max(codes))
```

```bash
python run_three_times.py
```

## 7. HTML report and traces

`pytest.ini` already creates `reports/report.html`. For a failed test:

```bash
playwright show-trace path/to/trace.zip
```

## 8. Commit

Record your real results in README.md first.

```bash
git init
git add .
git commit -m "Add Playwright tests and visual check for MyShopify"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

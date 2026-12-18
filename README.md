# MyShopify (Sauce Demo) – QA Automation Project

[![QA tests](https://github.com/Rosemary-Unichi/MyShopify-automation-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/Rosemary-Unichi/MyShopify-automation-tests/actions/workflows/tests.yml)

Manual testing, UI automation, API testing and CI for the public demo store https://sauce-demo.myshopify.com/.

**Tester:** Unichi Rosemary

## Results at a glance

- 26 test cases written and run manually: 21 passed, 4 failed (confirmed defects), 1 known issue
- 5 defects and 1 known issue reported
- **10 of 26 cases automated (38.5%)**: 6 UI, 3 API, 1 both
- GitHub Actions runs the API and UI tests on every push

## Documents

| Document | What it contains |
|---|---|
| [Final QA summary](docs/qa-summary.md) | Results, defects, CI history, known gaps and risks |
| [Coverage report](docs/coverage.md) | Every test case and whether it is automated |
| [CI workflow](.github/workflows/tests.yml) | The GitHub Actions file |
| [CI runs](https://github.com/Rosemary-Unichi/MyShopify-automation-tests/actions) | Run history, including a deliberate failure that turned the build red |

Demo video (2–3 minutes): [add link]

## What is tested

- **UI tests (Playwright for Python):** home page, catalog, search, cart, sold-out item, guest purchase and a visual check of the catalog page
- **API tests (requests and pytest):** product details, add to cart, change quantity and search, each with a success case, an invalid-input case and a response shape check, plus a response time check
- One API test is an expected failure: the cart accepts a quantity of 1,000,000 (defect DEF-04)

## Run the tests

Everything is in the [`myshopify-tests`](myshopify-tests) folder.

```
cd myshopify-tests
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
pytest tests/ui -v
pytest tests/api -v
```

## Known limitations

- The store limits repeated requests (HTTP 429). In CI, blocked API tests are reported as skipped, so a green build does not mean every API test ran.
- Login tests are skipped because the login form shows a CAPTCHA.
- The visual test uses separate screenshots for Windows and Linux.
- See the [final QA summary](docs/qa-summary.md) for the full list.
# MyShopify (Sauce Demo) tests

Playwright (Python) UI tests and API tests for https://sauce-demo.myshopify.com/.
The tests run automatically on GitHub Actions for every push.

## Install

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Run

```
pytest tests/ui -v
pytest tests/api -v
```

- `pytest tests/ui -v` runs the browser tests.
- `pytest tests/api -v` runs the API tests. The store limits repeated requests (HTTP 429), so these tests pause between requests and can take several minutes.
- To run only part of the API suite, use `-k`, for example `pytest tests/api -v -k product`.
- `python smoke.py` and `python run_three_times.py` are helper scripts for a quick check and for repeated runs.

Reports are saved in the `reports` folder.

## Tests

**UI tests** (`tests/ui`)
- Happy paths: MS-001, MS-003, MS-007, MS-021 (guest purchase)
- Negative and edge: MS-011, MS-013, MS-017, MS-019
- Visual regression: MS-002 (catalog page)

The visual test compares screenshots stored in `snapshots`. Windows and Linux have separate files (`catalog-chromium-win32.png` and `catalog-chromium-linux.png`). To save a new screenshot after an intended change, run it with `--update-baseline`.

**API tests** (`tests/api`)
Product details, add to cart, change quantity and search. Each has a success case, an invalid-input case and a response shape check, plus a response time check. One test is an expected failure (`xfail`) because the cart accepts a quantity of 1,000,000 (defect DEF-04).

## Results

UI tests, three runs in a row: no failures, 7 passed and 2 skipped.

GitHub Actions (run #3): UI 7 passed and 2 skipped; API 5 passed, 4 skipped because of the store's rate limit, 1 expected failure.

## Known limitations and flaky behaviour

- MS-013 and MS-017: a login CAPTCHA blocks automation, so they are skipped. They passed in manual testing on 27/11/2026.
- MS-021: checkout once stayed on United Kingdom, probably because the page was still loading. Added a check and retry.
- MS-021: the card expiry date was once rejected, possibly because of how it was typed. It is now typed slowly, digits only.
- One run failed with a network (DNS) error.
- API tests: the store sometimes blocks requests (HTTP 429). In CI, blocked tests are reported as skipped.

## Proof that the tests can fail

```
pytest demo_failures/test_proof.py
```

Both tests are expected to FAIL: one catches a known defect (placeholder product description), the other uses a deliberately wrong search word.

CI was also shown to fail on purpose: changing an expected value in an API test turned the GitHub Actions build red, and reverting it turned it green again.
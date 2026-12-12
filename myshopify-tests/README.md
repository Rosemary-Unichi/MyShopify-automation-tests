# MyShopify (Sauce Demo) Playwright tests

## Install
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    playwright install chromium

## Run
    pytest -v -rs
    python run_three_times.py

Reports are saved in the `reports` folder.

## Tests
- Happy path: MS-001, MS-003, MS-007, MS-021 (guest purchase)
- Negative and edge: MS-011, MS-013, MS-017, MS-019
- Visual regression: MS-002 (Catalog page)

Playwright for Python has no `to_have_screenshot()`, so the visual check
compares screenshots using Pillow. The baseline is in `snapshots`.

## Results
Three runs in a row: no failures. 7 passed and 2 skipped.

## Known limitations and flaky behaviour
- MS-013 and MS-017: a login CAPTCHA blocks automation, so they are skipped.
  They passed in manual testing on 27/11/2026.
- MS-021: checkout once stayed on United Kingdom, probably because the page
  was still loading. Added a check and retry.
- MS-021: the card expiry date was once rejected, possibly because of how it
  was typed. It is now typed slowly, digits only.
- One run failed with a network (DNS) error.
## Proof that the tests can fail
    pytest demo_failures/test_proof.py
Both tests are expected to FAIL: one catches defect DEF-01 (placeholder
product description), the other uses a deliberately wrong search word.
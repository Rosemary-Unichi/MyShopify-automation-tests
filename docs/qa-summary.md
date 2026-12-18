# MyShopify (Sauce Demo) – Final QA Summary Report

| | |
|---|---|
| **Application** | https://sauce-demo.myshopify.com/ (public demo store) |
| **Tester** | Unichi Rosemary |
| **Tools** | Playwright for Python, pytest, requests, GitHub Actions |
| **Repository** | https://github.com/Rosemary-Unichi/MyShopify-automation-tests |
| **Date** | 17 December 2026 |

## 1. Summary

I wrote 26 test cases for the store and ran them by hand. I then automated 10 of them (38.5%) with Playwright UI tests and API tests, and set up GitHub Actions to run both suites on every push. The manual run found **5 defects** and **1 known issue**. All 5 defects are still recorded as "New". CI is working: it turned green once the tests were adjusted for the store's limits, and it turned red when I broke a test on purpose.

## 2. Manual test results (26 test cases, 158 steps)

| Result | Test cases | Steps |
|---|---|---|
| Passed | 21 | 152 |
| Failed (confirmed defects) | 4 (MS-002, MS-022, MS-023, MS-024) | 5 |
| Known issue (observation) | 1 | 1 |
| Blocked / not run | 0 | 0 |

Regression checklist (R-01 to R-10): 7 passed, 3 failed (R-07 Wish list, R-08 Refer a friend, R-09 quantity of 1,000,000).

## 3. Automation coverage

**10 of 26 test cases are automated = 38.5%.**

| Status | Cases |
|---|---|
| Automated UI | 6 |
| Automated API | 3 |
| Automated UI + API | 1 |
| Manual only | 11 |
| Not automated | 5 |

The full case-by-case table is in [coverage.md](coverage.md). Two UI tests (MS-013 and MS-017) are written but always skipped because the login form shows a CAPTCHA, so I counted them as manual only.

### Automated test results

| Suite | Passed | Skipped | Expected failure |
|---|---|---|---|
| UI (CI run #3) | 7 | 2 (login CAPTCHA) | 0 |
| API (CI run #3) | 5 | 4 (store rate limit, HTTP 429) | 1 |

On my laptop, the 10 API tests gave 9 passed and 1 expected failure. I ran them in separate groups to avoid the store's rate limit, so this was not one single run.

The API suite covers 5 endpoints: product details, add to cart, change cart quantity, search suggestions, plus a response time check. Each has a 2xx case, a 4xx case and a response shape check, except where noted in section 6. The expected failure is `test_huge_quantity_rejected`: the cart accepts a quantity of 1,000,000, which is defect DEF-04. It is marked as an expected failure so the build stays green but the bug stays visible.

## 4. Continuous integration

The workflow (`.github/workflows/tests.yml`) installs the tools, runs the API suite and the UI suite, and saves the HTML reports.

| Run | Result | What happened |
|---|---|---|
| #1 | Failed | API tests blocked by the store (429); the visual test had no Linux screenshot |
| #2 | Failed | API tests still blocked; the Linux screenshot was created |
| #3 | **Passed** | Linux screenshot added; blocked API tests are reported as skipped |
| #4 | **Failed (on purpose)** | I changed an expected value from 200 to 201 and the build turned red as it should |
| #5 | [**Passed** – change reverted, build green again] | Change reverted; expected to pass |

## 5. Defects found

| ID | Title | Severity | Priority | Status |
|---|---|---|---|---|
| DEF-01 | Size and colour options missing on Bronze sandals, Grey jacket and Striped top | High | High | New |
| DEF-02 | "Wish list" link does nothing | Medium | Medium | New |
| DEF-03 | "Refer a friend" link does nothing | Low | Medium | New |
| DEF-04 | Cart and checkout accept a quantity of 1,000,000 | High | Medium | New |
| DEF-05 | "Black heels" page shows a jeans photo, only "Red" colour and a /flower-print-jeans URL | Medium | Medium | New |

**Known issue KI-01 (not counted as a defect):** checkout accepts "." as the street address and city, and the order is confirmed.

**Check before submitting:** my regression checklist records R-06 (size options) and R-10 (Black heels page) as passed, which suggests DEF-01 and DEF-05 may be fixed, yet both are still "New". Re-test them and update the status. The checklist also shows "Date run" as 1 December but "Build tested" as 3 December, so check those dates.

## 6. Known gaps and risks

- **62% of cases are not automated.** The 11 manual-only and 5 non-automated cases include sign-up, login, payment, multiple items in the cart, search by number, empty checkout, Wish list, Refer a friend and keyboard navigation.
- **API tests are not fully reliable in CI.** The store limits repeated requests from GitHub's computers, so 4 of 10 API tests were skipped in run #3. A green build does not mean those 4 ran. Passing results for them come only from my laptop.
- **Some API tests don't cover every endpoint case.** For example, the cart quantity test checks adding to the cart, but not the checkout step.
- **No automated test for DEF-01, DEF-02, DEF-03 or DEF-05.** These defects were found manually and are not guarded against returning.
- **Login and account tests are blocked by CAPTCHA.** Login, sign-up and password cases can only be tested by hand.
- **The visual test depends on screenshots.** It only passes on the platform where its screenshot was created, so there are separate Windows and Linux files. Any intended change to the catalog page needs both updated.
- **Testing a live store.** The store can change or go offline without notice, which can cause failures unrelated to my code. Real network drops also caused one failed run on my laptop.
- **Only Chromium on a desktop screen was tested.** No Firefox, Safari, mobile or accessibility tests.
- **No performance, load or security testing.** The single response time check (under 2 seconds) is only a basic check.
- **CI places orders.** If MS-021 (guest purchase) completes an order, each push adds a test order to a shared store. [Confirm whether it does.]

## 7. Recommendations

1. Fix DEF-01 and DEF-04 first, as they affect buying and stock.
2. Add API tests for the cart total after a quantity change and for the checkout step.
3. Re-test DEF-01 and DEF-05, update their statuses and re-run the regression checklist.
4. Run the API tests against a store you control, or with a test account, to avoid the rate limit.
5. Add a scheduled daily CI run once the API tests are stable.

## 8. Reports and evidence

- Coverage table: [coverage.md](coverage.md) / `MyShopify_coverage_report.xlsx`
- Test cases: `MyShopify_main_test_case_documentation.xlsx`
- Bug report: `MyShopify_bug_report.xlsx`
- CI workflow: `.github/workflows/tests.yml`
- CI runs: https://github.com/Rosemary-Unichi/MyShopify-automation-tests/actions

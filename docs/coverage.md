# MyShopify coverage report

Automation coverage: **10 of 26 cases (38.5%)**. API tests are written but not all verified yet (store rate limit, HTTP 429).

| test_case_id | description | automation_status | test_file_reference | reason_or_note |
|---|---|---|---|---|
| MS-001 | Verify that the homepage loads successfully | Automated UI | tests/ui/test_store.py |  |
| MS-002 | Verify that products are displayed correctly with the right description | Automated UI | tests/ui/test_visual.py | Checks page layout only; descriptions (DEF-01) are checked in demo_failures/test_proof.py |
| MS-003 | Verify that the user can search for products with a valid name | Automated UI + API | tests/ui/test_store.py; tests/api/test_api.py |  |
| MS-004 | Verify that the user can register with valid credentials | Manual only |  | Account form: CAPTCHA risk (seen on login; sign-up not tried) |
| MS-005 | Verify that the user can log in with valid credentials | Manual only |  | Login is blocked by CAPTCHA |
| MS-006 | Verify that the user can add an item to the cart | Automated API | tests/api/test_api.py | API adds Grey jacket (case uses Bronze sandals) |
| MS-007 | Verify that the user can remove an item from the cart | Automated UI | tests/ui/test_store.py |  |
| MS-008 | Verify that the user can add more than one item to the cart | Not automated |  | Not scripted yet |
| MS-009 | Verify that the user can increase the quantity of an item in the cart | Automated API | tests/api/test_api.py | API sets quantity to 2 (case uses 3); page total not checked |
| MS-010 | Verify that the user can make payment after entering all required delivery details | Manual only |  | Payment flow kept manual to avoid more orders on a shared demo store |
| MS-011 | Verify that a search with no matching term returns no products | Automated UI | tests/ui/test_store.py |  |
| MS-012 | Verify that the user cannot register with an invalid email | Manual only |  | Account form: CAPTCHA risk (seen on login; sign-up not tried) |
| MS-013 | Verify that the user cannot log in with an invalid password | Manual only |  | UI script exists but is skipped: Login is blocked by CAPTCHA |
| MS-014 | Verify that the user cannot pay without entering the required delivery address | Manual only |  | Payment flow kept manual to avoid more orders on a shared demo store |
| MS-015 | Verify search behaviour when a number is entered | Not automated |  | Not scripted yet |
| MS-016 | Verify that the user cannot register with an empty email field | Manual only |  | Account form: CAPTCHA risk (seen on login; sign-up not tried) |
| MS-017 | Verify that the user cannot log in with an empty password field | Manual only |  | UI script exists but is skipped: Login is blocked by CAPTCHA |
| MS-018 | Verify that the user cannot check out with an empty cart | Not automated |  | Not scripted yet |
| MS-019 | Verify that the user cannot add a sold-out item to the cart | Automated UI | tests/ui/test_store.py |  |
| MS-020 | Verify that checkout does not accept a placeholder address (".") | Manual only |  | Payment flow kept manual to avoid more orders on a shared demo store |
| MS-021 | Verify that a guest user can complete a purchase | Automated UI | tests/ui/test_store.py |  |
| MS-022 | Verify that the Wish list link opens the wish list | Not automated |  | Feature is broken (DEF-02); not scripted |
| MS-023 | Verify that the Refer a friend link opens the referral feature | Not automated |  | Feature is broken (DEF-03); not scripted |
| MS-024 | Verify that the user cannot order more than the available quantity of an item | Automated API | tests/api/test_api.py | API covers adding 1,000,000 to the cart (DEF-04), not the checkout step (DEF-05) |
| MS-025 | Verify that the cart keeps the right item and quantity after logout and login | Manual only |  | Needs login: Login is blocked by CAPTCHA |
| MS-026 | Verify that the homepage can be navigated using the keyboard only | Manual only |  | Focus order and visibility need human judgement |

import re

import pytest
from playwright.sync_api import Error, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/account/login"

    def __init__(self, page):
        super().__init__(page)
        self.form = page.locator("form").filter(
            has=page.locator("input[name='customer[password]']"))
        self.email = self.form.locator("input[name='customer[email]']")
        self.password = self.form.locator("input[name='customer[password]']")
        self.sign_in = self.form.get_by_role(
            "button", name=re.compile("sign in|log in", re.I))
        self.error = page.get_by_text(
            re.compile("incorrect email or password", re.I))

    def captcha_showing(self):
        # The CAPTCHA sits inside a frame, so look through every frame
        for frame in self.page.frames:
            try:
                link = frame.locator("a[href*='hcaptcha.com/privacy']")
                if link.filter(visible=True).count() > 0:
                    return True
            except Error:
                pass  # the frame closed while we were checking it
        return False

    def login(self, username, password):
        self.email.fill(username)
        self.password.fill(password)
        self.sign_in.click()

        try:
            expect(self.error.first).to_be_visible(timeout=15_000)
        except AssertionError:
            self.skip_if_challenged()
            if self.captcha_showing():
                pytest.skip("CAPTCHA appeared; test this case manually")
            raise  # no CAPTCHA, so this is a real failure
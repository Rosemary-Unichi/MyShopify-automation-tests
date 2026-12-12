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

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

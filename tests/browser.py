"""Exercise the generated report in the hosted runner's installed Chrome."""
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
    page = browser.new_page(viewport={"width": 1000, "height": 780}, device_scale_factor=1)
    page.goto((Path("docs/index.html").resolve()).as_uri())
    missing = page.get_by_role("button", name="Missing 1")
    missing.click()
    expect(page.locator("details:visible")).to_have_count(1)
    row = page.locator("details:visible summary")
    row.focus()
    row.press("Enter")
    expect(page.get_by_text("references/format.md · line 3")).to_be_visible()
    if len(sys.argv) == 2:
        page.screenshot(path=sys.argv[1], full_page=True)
    page.get_by_role("button", name="All files").click()
    expect(page.locator("details:visible")).to_have_count(5)
    page.set_viewport_size({"width": 320, "height": 760})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    browser.close()

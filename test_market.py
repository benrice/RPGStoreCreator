from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(Path("web/index.html").resolve().as_uri())
    def click(name):
        page.get_by_role("button", name=name, exact=True).first.click(timeout=2000)
    assert page.locator("nav button").count() == 2
    click("Sell to shop")
    page.fill("#item","Jade idol")
    page.fill("#value","300")
    click("Confirm")
    assert "cannot afford" in page.inner_text("#error")
    page.fill("#value","40")
    click("Confirm")
    assert "120 gp" not in page.inner_text("#shop h3")
    assert "80 gp" in page.inner_text("#shop h3")
    page.reload()
    row = page.locator("tr").filter(has_text="Jade idol")
    row.locator("button").click()
    click("Confirm")
    assert row.locator("button").is_disabled()
    assert "120 gp" in page.inner_text("#shop h3")
    click("+ Settlement")
    page.fill("#name","Edgewood")
    page.select_option("#size",index=1)
    click("Confirm")
    assert page.locator("nav button").count() == 4
    page.select_option("#places",index=1)
    assert page.locator("nav button").count() == 6
    page.evaluate("data[town].shops[0].dc=14;render()")
    click("Buy")
    page.fill("#roll","14")
    assert "0.9 gp" in page.inner_text("#quote")
    click("Confirm")
    page.set_viewport_size({"width":375,"height":800})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    browser.close()
    print('Market tests passed')

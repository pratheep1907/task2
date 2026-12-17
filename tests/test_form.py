"""Browser tests. Needs: pip install playwright; playwright install chromium"""
import csv, datetime, pathlib
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
url = (root / "site/book.html").as_uri()
day = lambda n: (datetime.date.today() + datetime.timedelta(n)).isoformat()
good = dict(service="SERVICE-9101", date=day(1), time="11:00", name="Test Customer", problem="Switch sparks when used.")
cases = [
 ("T01", "Normal input: electrical wiring repair", good, "Details accepted"),
 ("T02", "All fields empty", {}, "Fix 5 fields"),
 ("T03", "Wrong time for service (09:00)", {**good, "time": "09:00"}, "only available at 11:00"),
 ("T04", "Past date", {**good, "date": day(-1)}, "from tomorrow"),
]
with sync_playwright() as p, open(root / "validation.csv", "w", newline="") as f:
    out = csv.writer(f); out.writerow("test_id,test_case,expected,observed,pass_fail,evidence".split(","))
    b = p.chromium.launch(); page = b.new_page(viewport={"width": 800, "height": 900})
    for tid, title, values, expected in cases:
        page.goto(url)
        for k, v in values.items():
            (page.select_option if k in ("service", "time") else page.fill)("#" + k, v)
        page.click("button")
        seen = " | ".join(t for t in page.locator("#summary,.error,#done").all_inner_texts() if t)
        page.screenshot(path=str(root / f"tests/{tid}.png"), full_page=True)
        out.writerow([tid, title, f"Page shows: {expected}", seen, "Pass" if expected in seen else "Fail", f"tests/{tid}.png"])
    page.set_viewport_size({"width": 360, "height": 800}); page.goto(url)
    w = page.evaluate("document.documentElement.scrollWidth")
    page.screenshot(path=str(root / "tests/T05.png"), full_page=True)
    out.writerow(["T05", "Phone width 360 px", "Page width 360", f"Page width {w}", "Pass" if w == 360 else "Fail", "tests/T05.png"])
    b.close()

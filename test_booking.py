"""Run: python test_booking.py  (needs: pip install playwright && playwright install chromium)"""
import csv, datetime, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).parent.resolve()
subprocess.run([sys.executable, "build.py"], cwd=root, check=True, capture_output=True)
subprocess.run([sys.executable, "build.py", "tests/empty.csv", "tests/out-empty"], cwd=root, check=True, capture_output=True)
day = lambda n: (datetime.date.today() + datetime.timedelta(n)).isoformat()
rows = []
with sync_playwright() as p:
    browser = p.chromium.launch(); page = browser.new_page()
    url = (root / "site/booking.html").as_uri()
    def text(i): return page.inner_text("#" + i).strip()
    def run(tid, case, expected, values, check, query="?service=SERVICE-0001"):
        page.goto(url + query)
        for k, v in values.items():
            (page.select_option if k in ("service", "time") else page.fill)("#" + k, v)
        page.click("#send")
        seen = " | ".join(t for t in map(text, ["summary", "service-error", "customer-error", "date-error", "time-error", "result"]) if t)
        shot = f"tests/{tid}.png"; page.screenshot(path=root / shot, full_page=True)
        rows.append([tid, case, expected, seen, "Pass" if check() else "Fail", shot])
    good = {"customer": "Test Person", "date": day(1), "time": "11:00"}
    run("T01", "Normal input", "Valid message and no errors", good, lambda: "are valid" in text("result") and not text("summary"))
    run("T02", "Missing or empty input", "Errors for all four fields", {}, lambda: all(text(f + "-error") for f in ["service", "customer", "date", "time"]), "")
    run("T03", "Constraint violation: wrong time slot", "Time error that names 11:00", {**good, "time": "09:00"}, lambda: "11:00" in text("time-error") and not text("result"))
    run("T04", "Constraint violation: past date", "Date error", {**good, "date": day(-1)}, lambda: "later date" in text("date-error") and not text("result"))
    run("T05", "Constraint violation: name with digits", "Name error", {**good, "customer": "1234"}, lambda: "letters" in text("customer-error") and not text("result"))
    page.goto((root / "tests/out-empty/booking.html").as_uri())
    off = page.is_disabled("#send"); page.screenshot(path=root / "tests/T06.png")
    rows.append(["T06", "Empty input file", "Button disabled", "Button disabled" if off else "Button enabled", "Pass" if off else "Fail", "tests/T06.png"])
    page.set_viewport_size({"width": 360, "height": 800}); page.goto(url)
    w = page.evaluate("document.documentElement.scrollWidth"); page.screenshot(path=root / "tests/T07.png", full_page=True)
    rows.append(["T07", "Phone width 360 px", "Page width 360", f"Page width {w}", "Pass" if w == 360 else "Fail", "tests/T07.png"])
    browser.close()
with open(root / "validation.csv", "w", newline="") as f:
    csv.writer(f).writerows([["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]] + rows)
for r in rows: print(r[0], r[4], r[3])

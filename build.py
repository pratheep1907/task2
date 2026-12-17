"""Build static service pages: python build.py [input.csv] [output_dir]"""
import csv, re, sys, html, pathlib

FIELDS = ["service_id", "name", "duration_min", "price", "available_slot"]
RULES = {"service_id": r"SERVICE-\d{4}", "name": r".+", "duration_min": r"[1-9]\d*",
         "price": r"\d+(\.\d{1,2})?", "available_slot": r"([01]\d|2[0-3]):[0-5]\d"}
CSS = """:root{color-scheme:light dark;--bg:#f3f6f8;--card:#fff;--ink:#14222e;--line:#b8c7d1;--accent:#075e73}
@media(prefers-color-scheme:dark){:root{--bg:#101a22;--card:#192731;--ink:#edf4f7;--line:#425866;--accent:#72d2e8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.55 system-ui,sans-serif}
header,main,footer{max-width:66rem;margin:auto;padding:1rem}h1{line-height:1.15;font-size:clamp(1.6rem,5vw,2.6rem)}
a{color:var(--accent)}a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.skip{position:absolute;left:-999px}.skip:focus{left:1rem}
.list{list-style:none;padding:0;display:grid;gap:.75rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,18rem),1fr))}
.list li,.detail{background:var(--card);border:1px solid var(--line);border-left:.4rem solid var(--accent);border-radius:.5rem;padding:1rem}
h2{font-size:1.2rem;margin:0}
header{display:flex;flex-wrap:wrap;gap:1rem;justify-content:space-between}
form{max-width:32rem}label{display:block;font-weight:600;margin-top:1rem}
input,select,textarea,button{font:inherit;width:100%;padding:.6rem;border:1px solid var(--line);border-radius:.4rem;background:var(--card);color:var(--ink)}
button{margin-top:1rem;background:var(--accent);color:var(--bg);font-weight:600}
:is(input,select,textarea,button):focus-visible{outline:3px solid var(--accent);outline-offset:2px}
[aria-invalid=true]{border:2px solid var(--bad)}.error,#summary{color:var(--bad);margin:.25rem 0}#done{font-weight:600}
:root{--bad:#a4161a}@media(prefers-color-scheme:dark){:root{--bad:#ff9b9b}}dl{display:grid;grid-template-columns:auto 1fr;gap:.25rem 1rem}dt{font-weight:600}dd{margin:0}"""

def page(title, body, root=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{root}styles.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a href="{root}index.html">Service booking (practice project)</a><a href="{root}book.html">Book a service</a></header>
<main id="main">{body}</main>
<footer>All data is synthetic. The booking form is a demo: nothing is sent or saved. The price currency is not specified in the source.</footer></body></html>"""

def details(r):
    v = {k: html.escape(r[k]) if r[k] else "Not provided" for k in FIELDS}
    if r["duration_min"]: v["duration_min"] += " minutes"
    return (f"<dl><dt>Service ID</dt><dd>{v['service_id']}</dd><dt>Duration</dt><dd>{v['duration_min']}</dd>"
            f"<dt>Price</dt><dd>{v['price']}</dd><dt>Available slot</dt><dd>{v['available_slot']}</dd></dl>")

def build(src, out, extra=None):
    with open(src, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if extra:
        with open(extra, newline="", encoding="utf-8") as f: rows += list(csv.DictReader(f))
    if reader.fieldnames and set(FIELDS) - set(reader.fieldnames):
        sys.exit(f"ERROR missing columns: {sorted(set(FIELDS) - set(reader.fieldnames))}")
    good, log, seen = [], [], set()
    for n, raw in enumerate(rows, 2):
        r = {k: (raw.get(k) or "").strip() for k in FIELDS}
        bad = [k for k in FIELDS if r[k] and not re.fullmatch(RULES[k], r[k])]
        if not r["service_id"] or bad or r["service_id"] in seen:
            why = "missing service_id" if not r["service_id"] else f"invalid {bad}" if bad else "duplicate service_id"
            log.append(f"REJECTED line {n}: {why}")
            continue
        seen.add(r["service_id"])
        log += [f"WARNING line {n}: missing {k}" for k in FIELDS if not r[k]]
        good.append(r)
    out = pathlib.Path(out); (out / "services").mkdir(parents=True, exist_ok=True)
    for old in (out / "services").glob("*.html"): old.unlink()
    (out / "styles.css").write_text(CSS)
    items = ""
    for r in good:
        sid = r["service_id"]; name = html.escape(r["name"] or "Name not provided")
        items += f'<li><h2><a href="services/{sid}.html">{name} ({sid})</a></h2>{details(r)}</li>'
        (out / "services" / f"{sid}.html").write_text(page(f"{name} ({sid})",
            f'<h1>{name}</h1><div class="detail">{details(r)}</div><p><a href="../book.html?service={sid}">Book this service</a></p><p><a href="../index.html">Back to all services</a></p>', "../"))
    listing = f'<p>{len(good)} services listed.</p><ul class="list">{items}</ul>' if good else "<p>No services are available. Add valid rows to the input file and build again.</p>"
    (out / "index.html").write_text(page("Services", "<h1>Services</h1>" + listing))
    options = "".join(f'<option value="{r["service_id"]}" data-slot="{r["available_slot"]}">{html.escape(r["name"] or "Name not provided")} ({r["service_id"]})</option>'
                      for r in sorted(good, key=lambda r: not r["service_id"].startswith("SERVICE-91")))
    times = "".join(f"<option>{t}</option>" for t in sorted({r["available_slot"] for r in good if r["available_slot"]}))
    def field(i, label, control):
        return f'<label for="{i}">{label}</label>{control}<p class="error" id="{i}-error"></p>'
    def attrs(i): return f'id="{i}" name="{i}" aria-describedby="{i}-error"'
    form = ("<h1>Book a service</h1><p>All fields are required. Use made-up details only.</p><p id=\'summary\' role=\'alert\'></p><form id=\'booking\' novalidate>"
        + field("service", "Service", f'<select {attrs("service")}><option value="">Choose a service</option>{options}</select>')
        + field("date", "Date (from tomorrow)", f'<input type="date" {attrs("date")}>')
        + field("time", "Time", f'<select {attrs("time")}><option value="">Choose a time</option>{times}</select>')
        + field("name", "Your name", f'<input {attrs("name")} autocomplete="off">')
        + field("problem", "What needs fixing?", f'<textarea rows="3" {attrs("problem")}></textarea>')
        + '<button>Check booking</button></form><p id="done" role="status"></p><script src="form.js"></script>')
    (out / "book.html").write_text(page("Book a service", form))
    (out / "form.js").write_text(pathlib.Path(__file__).with_name("form.js").read_text(encoding="utf-8"), encoding="utf-8")
    log.append(f"BUILT {len(good)} service pages from {len(rows)} rows")
    print("\n".join(log))

args = sys.argv[1:]
if args: build(*args)
else: build("input/practice-data.csv", "site", "input/electrical-examples.csv")

"""Opens every page of a site behind a password, signed in as an invented person, on one device. No model.
Everything about the site (address, names, passwords) comes in one line from the secret TEST_COPY; the list of pages comes from the site.
Only reading: besides the sign-in, every request that would change something is stopped. The log gets counts only.
  python3 robot/signed.py DEVICE every|main"""
import json, os, sys, time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); dev, much = sys.argv[1], sys.argv[2]
S = json.loads(os.environ["TEST_COPY"]); B = S["url"].rstrip("/"); device = json.load(open(f"{HERE}/devices.json"))[dev]
CHECKS = open(f"{HERE}/checks.js").read(); AXE = os.environ.get("AXE_JS", ""); OUT = f"results/signed-{dev}"; os.makedirs(OUT, exist_ok=True)
BUDGET = float(os.environ.get("ROBOT_MINUTES", "60")) * 60; T0 = time.time(); rows, stopped = [], {}

def context(pw, br, lang, state=None):
    o = {k: v for k, v in dict(pw.devices[device["base"]] if device.get("base") else {}).items() if k != "default_browser_type"}
    if device["engine"] == "firefox": o.pop("is_mobile", None)
    for k in ("viewport", "device_scale_factor", "is_mobile", "has_touch"):
        if k in device: o[k] = device[k]
    if o.get("device_scale_factor", 1) > 2: o["device_scale_factor"] = 2
    if device.get("dark"): o["color_scheme"] = "dark"
    if device.get("still"): o["reduced_motion"] = "reduce"
    c = br.new_context(**o, service_workers="block", locale={"ar": "ar-SA", "en": "en-GB"}[lang], timezone_id="Asia/Riyadh", http_credentials={"username": S["user"], "password": S["pass"], "origin": "{0.scheme}://{0.netloc}".format(urlsplit(B))}, storage_state=state)
    def gate(route):
        q = route.request; p = urlsplit(q.url).path
        if q.method in ("GET", "HEAD", "OPTIONS") or p.startswith("/api/auth/sign-in"): route.continue_()
        else: stopped[f"{q.method} {p}"] = stopped.get(f"{q.method} {p}", 0) + 1; route.abort()
    c.route("**/*", gate); return c

def sign_in(ctx):
    p = ctx.new_page(); p.goto(B + "/signin", wait_until="domcontentloaded", timeout=60000); p.wait_for_selector("[name=email]", timeout=30000); p.wait_for_timeout(1500)
    p.screenshot(path=f"{OUT}/signin.jpg", type="jpeg", quality=55); p.fill("[name=email]", S["email"]); p.fill("[name=password]", S["person"]); p.press("[name=password]", "Enter")
    p.wait_for_function("!location.pathname.startsWith('/signin')", timeout=45000); p.wait_for_timeout(1000); s = ctx.storage_state(); p.close(); return s

def visit(ctx, path, lang):
    page = ctx.new_page(); errs, bad = [], []; row = {"path": path, "lang": lang}
    page.on("crash", lambda: errs.append("THE PAGE CRASHED")); page.on("pageerror", lambda e: errs.append(str(e)[:300]))
    page.on("console", lambda m: errs.append("console: " + m.text[:300]) if m.type == "error" else None)
    page.on("response", lambda r: bad.append(f"{r.status} {urlsplit(r.url).path[:140]}") if r.status >= 400 else None)
    try:
        t = time.time(); r = page.goto(f"{B}/{lang}{'' if path == '/' else path}", wait_until="domcontentloaded", timeout=60000); row["status"] = r.status if r else None
        try: page.wait_for_function("(document.body.innerText||'').trim().length>80", timeout=15000)
        except Exception: row["slowText"] = True
        row["textAfter"] = round(time.time() - t, 1)
        try: page.wait_for_load_state("networkidle", timeout=4000)
        except Exception: pass
        if device.get("font"): page.add_style_tag(content=f"html{{font-size:{device['font']}%!important;-webkit-text-size-adjust:{device['font']}%!important;text-size-adjust:{device['font']}%!important}}"); page.wait_for_timeout(300)
        row["shot"] = f"{len(rows):03d}.jpg"; page.screenshot(path=f"{OUT}/{row['shot']}", type="jpeg", quality=55)
        h, vh = page.evaluate("[document.documentElement.scrollHeight, innerHeight]"); row["tall"] = round(h / max(1, vh), 1)
        for i in range(1, min(6, int(h / vh) + 1)): page.evaluate(f"scrollTo(0,{i}*innerHeight*0.92)"); page.wait_for_timeout(220); page.screenshot(path=f"{OUT}/{len(rows):03d}-{i}.jpg", type="jpeg", quality=50)
        page.evaluate("scrollTo(0,0)"); row["at"] = urlsplit(page.url).path; row.update(page.evaluate(f"({CHECKS})({json.dumps(lang)})")); row.pop("links", None)
        if row["at"].startswith("/signin"): row["broken"] = "sent back to the sign-in page"
        if AXE: page.add_script_tag(path=AXE); row["axe"] = page.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,at:v.nodes.slice(0,3).map(x=>x.target.join(' ')+' '+(x.failureSummary||'').slice(0,160))})))")
    except Exception as e: row["broken"] = str(e)[:300]
    row["errors"] = list(dict.fromkeys(errs))[:8]; row["requests"] = list(dict.fromkeys(bad))[:8]; rows.append(row)
    json.dump({"device": dev, "engine": device["engine"], "simulated": True, "rows": rows, "stopped": stopped}, open(f"{OUT}/facts.json", "w"), ensure_ascii=False, indent=1)
    try: page.close()
    except Exception: pass

with sync_playwright() as pw:
    br = getattr(pw, device["engine"]).launch(headless=True); first = context(pw, br, "en"); state = sign_in(first)
    world = first.request.get(B + "/__testers/pages.json").json(); first.close(); todo = [p for p, main in world["pages"] if main or much == "every"]
    for lang in world["langs"]:
        ctx = context(pw, br, lang, state)
        for p in todo:
            if time.time() - T0 > BUDGET: break
            visit(ctx, p, lang)
        ctx.close()
    br.close()
n = lambda f: sum(1 for r in rows if f(r))
print(f"{dev}: {len(rows)} of {len(todo) * len(world['langs'])} visits, {n(lambda r: r.get('broken'))} did not open, {n(lambda r: r.get('errors'))} with errors, {n(lambda r: r.get('sideways', 0) > 1)} too wide, {round(time.time() - T0)} s")
if not rows or all(r.get("broken") for r in rows): sys.exit(1)

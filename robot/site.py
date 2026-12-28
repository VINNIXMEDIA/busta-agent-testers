"""Opens every public page of a website on one device and writes down what is wrong. No model, no sign-in.
It only reads: every request that is not a GET is stopped here, so nothing is ever sent to the site.
  python3 robot/site.py APP DEVICE     (robot/sites.json, robot/devices.json; output in results/APP-DEVICE)
The log of a public repository is public, so only counts are printed."""
import json, os, re, sys, time
from urllib.parse import urlsplit, urlunsplit
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
app, dev = sys.argv[1], sys.argv[2]
site = json.load(open(f"{HERE}/sites.json"))[app]
if os.environ.get("SITE_URL"): site["url"] = os.environ["SITE_URL"]
device = json.load(open(f"{HERE}/devices.json"))[dev]
OUT = f"results/{app}-{dev}"; os.makedirs(OUT, exist_ok=True)
CHECKS = open(f"{HERE}/checks.js").read()
AXE = os.environ.get("AXE_JS", "")
BUDGET = float(os.environ.get("ROBOT_MINUTES", "14")) * 60
T0 = time.time()
rows, stopped, links = [], [], {}
origin = lambda u: "{0.scheme}://{0.netloc}".format(urlsplit(u))
clean = lambda u: urlunsplit(urlsplit(u)._replace(query="", fragment="")).rstrip("/")

def context(pw, br, extra=None):
    o = {k: v for k, v in dict(pw.devices[device["base"]] if device.get("base") else {}).items() if k != "default_browser_type"}
    if device["engine"] == "firefox": o.pop("is_mobile", None)
    for k in ("viewport", "device_scale_factor", "is_mobile", "has_touch"):
        if k in device: o[k] = device[k]
    if o.get("device_scale_factor", 1) > 2: o["device_scale_factor"] = 2  # smaller pictures
    if device.get("dark"): o["color_scheme"] = "dark"
    if device.get("still"): o["reduced_motion"] = "reduce"
    o.update(extra or {}, service_workers="block")
    c = br.new_context(**o)
    def gate(route):
        if route.request.method in ("GET", "HEAD", "OPTIONS"): route.continue_()
        else:
            stopped.append(f"{route.request.method} {urlsplit(route.request.url).path}"); route.abort()
    c.route("**/*", gate)
    return c

def visit(ctx, url, lang, tag, act=None):
    page = ctx.new_page(); errs, bad = [], []
    page.on("crash", lambda: errs.append("THE PAGE CRASHED"))
    page.on("pageerror", lambda e: errs.append(str(e)[:300]))
    page.on("console", lambda m: errs.append("console: " + m.text[:300]) if m.type == "error" else None)
    page.on("response", lambda r: bad.append(f"{r.status} {r.url[:160]}") if r.status >= 400 else None)
    page.on("requestfailed", lambda r: bad.append(f"failed {r.method} {r.url[:160]} {r.failure}") if r.method == "GET" and "abort" not in str(r.failure).lower() and "cancel" not in str(r.failure).lower() else None)
    row = {"url": url, "lang": lang, "tag": tag}
    try:
        t = time.time(); r = page.goto(url, wait_until="domcontentloaded", timeout=45000); row["status"] = r.status if r else None
        try: page.wait_for_function("(document.body.innerText||'').trim().length>120", timeout=20000)
        except Exception: row["slowText"] = True
        row["textAfter"] = round(time.time() - t, 1)
        try: page.wait_for_load_state("networkidle", timeout=8000)
        except Exception: pass
        if device.get("font"): page.add_style_tag(content=f"html{{font-size:{device['font']}%!important;-webkit-text-size-adjust:{device['font']}%!important;text-size-adjust:{device['font']}%!important}}"); page.wait_for_timeout(300)
        if act: row["act"] = act(page)
        # scroll through, so that late pictures and scenes load
        h = page.evaluate("document.documentElement.scrollHeight"); vh = page.evaluate("innerHeight"); n = min(12, int(h / max(1, vh)) + 1)
        for i in range(n):
            page.evaluate(f"scrollTo(0,{i}*innerHeight)"); page.wait_for_timeout(180)
            if tag == "page" and i < 8 and site.get("everyScreen"): page.screenshot(path=f"{OUT}/{len(rows):03d}-{i}.jpg", type="jpeg", quality=50)
        page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(200)
        row["at"] = page.url; row.update(page.evaluate(f"({CHECKS})({json.dumps(('ar' if '/ar' in urlsplit(url).path else 'en') if site.get('byPath') else lang)})"))
        row["shot"] = f"{len(rows):03d}.jpg"
        page.screenshot(path=f"{OUT}/{row['shot']}", type="jpeg", quality=55, full_page=h < 7000)
        if h >= 7000 and tag == "page" and not site.get("everyScreen"):
            for i in range(1, min(14, int(h / vh) + 1)): page.evaluate(f"scrollTo(0,{i}*innerHeight*0.95)"); page.wait_for_timeout(350); page.screenshot(path=f"{OUT}/{len(rows):03d}-{i}.jpg", type="jpeg", quality=50)
        if AXE and tag == "page":
            page.add_script_tag(path=AXE)
            row["axe"] = page.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,at:v.nodes.slice(0,3).map(x=>x.target.join(' ')+' '+(x.failureSummary||'').slice(0,160))})))")
    except Exception as e: row["broken"] = str(e)[:300]
    row["errors"] = list(dict.fromkeys(errs))[:8]; row["requests"] = list(dict.fromkeys(bad))[:8]
    rows.append(row); save()
    try: page.close()
    except Exception: pass
    return row

def save():
    json.dump({"app": app, "device": dev, "engine": device["engine"], "simulated": True, "rows": rows, "stopped": sorted(set(stopped)), "links": links}, open(f"{OUT}/facts.json", "w"), ensure_ascii=False, indent=1)

def main():
    from acts import ACTS
    with sync_playwright() as pw:
        kw = {"headless": True}
        if os.environ.get("CHROME") and device["engine"] == "chromium": kw.update(executable_path=os.environ["CHROME"], args=["--no-sandbox", "--disable-dev-shm-usage", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        only = os.environ.get("ROBOT_LANG")
        for lang in [only] if only else site["langs"]:
            br = getattr(pw, device["engine"]).launch(**kw)  # a fresh browser for each language
            ctx = context(pw, br, {"locale": {"ar": "ar-SY", "en": "en-GB", "nl": "nl-NL"}[lang]})
            if site.get("store"): ctx.add_init_script(f"try{{localStorage.setItem({json.dumps(site['store'])},{json.dumps(lang)})}}catch(e){{}}")
            todo = [site["url"] + p.replace("{lang}", lang) for p in site["pages"]]; done = set()
            while todo and len(done) < site.get("most", 30) and time.time() - T0 < BUDGET:
                u = todo.pop(0)
                if clean(u) in done: continue
                done.add(clean(u)); r = visit(ctx, u, lang, "page")
                for l in r.get("links", []):
                    links.setdefault(l, u); c = clean(l)
                    if origin(l) == origin(site["url"]) and c not in done and not re.search(site.get("skip", "^$"), urlsplit(l).path) and (not site.get("langPath") or f"/{lang}" in urlsplit(l).path) and not re.search(r"\.(pdf|png|jpe?g|webp|zip|apk)$", c): todo.append(c)
            for name in site.get("acts", []):
                if time.time() - T0 > BUDGET: break
                for u, act in ACTS[name](site["url"], lang): visit(ctx, u, lang, name, act)
            br.close()
    save()
    n = lambda f: sum(1 for r in rows if f(r))
    print(f"{dev}: {len(rows)} visits, {n(lambda r: r.get('broken'))} did not open, {n(lambda r: r.get('errors'))} with errors, {n(lambda r: r.get('sideways', 0) > 1)} too wide, {round(time.time() - T0)} s")
    if not rows or all(r.get("broken") for r in rows): sys.exit(1)

sys.path.insert(0, HERE); main()

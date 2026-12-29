"""Walks slowly through a website's story and tries what a visitor would touch. Same gate as site.py:
every request that is not a GET is stopped in this browser, so a pressed form never reaches the site.
  python3 robot/walk.py APP DEVICE"""
import json, os, sys, time
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(f"{HERE}/site.py").read().rsplit("sys.path.insert(0, HERE); main()", 1)[0]
exec(compile(src, "site.py", "exec"))
url = site["url"]; notes = []; k = [0]

def shot(p, name, wait=0):
    if wait: p.wait_for_timeout(wait)
    k[0] += 1; f = f"{k[0]:03d}-{name}.jpg"
    try: p.screenshot(path=f"{OUT}/{f}", type="jpeg", quality=72); notes.append([f, p.evaluate("Math.round(scrollY/innerHeight*10)/10"), p.url.split("//")[-1]])
    except Exception as e: notes.append([f, "no picture", str(e)[:120]])
    keep()
def keep(): json.dump({"app": app, "device": dev, "notes": notes, "stopped": sorted(set(stopped))}, open(f"{OUT}/walk.json", "w"), ensure_ascii=False, indent=1)
def say(*a): notes.append(list(a)); keep()
def go(p, path): p.goto(url + path, wait_until="domcontentloaded", timeout=45000); p.wait_for_timeout(3500)
def step(name, f):
    try: f()
    except Exception as e: say("stuck", name, str(e)[:260])
def slow(p, name, parts=0.5, most=70):
    vh = p.evaluate("innerHeight"); i = 0
    while i < most:
        shot(p, f"{name}-{i:02d}")
        a = p.evaluate("scrollY")
        for _ in range(5): p.evaluate(f"scrollBy(0,{vh * parts / 5})"); p.wait_for_timeout(110)
        p.wait_for_timeout(500); i += 1
        if p.evaluate("scrollY") <= a + 2: break
    say(name, "screens", round(p.evaluate("document.documentElement.scrollHeight") / vh, 1))
def fps(p, name):
    say(name, "frames a second while scrolling", p.evaluate("""()=>new Promise(r=>{let n=0,t=performance.now(),worst=0,l=t;const f=x=>{n++;worst=Math.max(worst,x-l);l=x;scrollBy(0,18);x-t<3000?requestAnimationFrame(f):r([Math.round(n/(x-t)*1000),Math.round(worst)+' ms the longest gap'])};requestAnimationFrame(f)})"""))

def hanoon(p, lang):
    en = lang == "en"; L = f"/{lang}"
    go(p, L); step("film", lambda: slow(p, f"{lang}-home", 0.5, 64))
    if en:
        go(p, L); step("speed", lambda: fps(p, "home"))
        for scene in ("walking", "training", "grooming", "veterinary", "boarding"):
            def play(scene=scene):
                go(p, L + "#" + scene); p.wait_for_timeout(1500); b = p.locator(f"#{scene} button, section[id={scene}] button")
                say(scene, "buttons", b.count())
                for i in range(min(3, b.count())):
                    b.nth(i).click(timeout=5000); shot(p, f"{scene}-{i}a", 500); shot(p, f"{scene}-{i}b", 1300)
            step(scene, play)
        def night():
            go(p, L + "#night"); p.wait_for_timeout(1500); t = p.locator("input[type=text],input:not([type])").first
            t.fill("Luna"); shot(p, "night-name", 1500); t.fill("Princess Buttercup von Hohenzollern the Third"); shot(p, "night-long", 1200)
        step("night", night)
    def menu():
        go(p, L + "/about"); b = p.get_by_role("button", name="Menu" if en else "القائمة")
        if not b.count(): b = p.get_by_role("button", name="Services" if en else "الخدمات")
        b.first.click(timeout=5000); shot(p, f"{lang}-menu", 900)
    step("menu", menu)
    def faq():
        go(p, L + "/faq"); q = p.locator("main details summary, main button[aria-expanded]")
        for i in range(min(6, q.count())): q.nth(i).click(timeout=4000); p.wait_for_timeout(250)
        p.evaluate("scrollTo(0,innerHeight*0.55)"); shot(p, f"{lang}-faq-open", 600); say("faq", p.locator("main").inner_text()[:1800])
    step("faq", faq)
    def shop():
        go(p, L + "/product"); s = p.locator("input[type=search], main input").first
        for w in (["leash", "food for a weak stomach", "zzz"] if en else ["طوق", "مريض", "ءءء"]):
            s.fill(w); s.scroll_into_view_if_needed(); shot(p, f"{lang}-search", 900); say("search", w, p.locator("main").inner_text()[-700:])
    step("shop", shop)
    def product():
        go(p, L + "/product/cat-backpack"); shot(p, f"{lang}-product"); b = p.get_by_role("button", name="Come closer" if en else "اقترب")
        if b.count(): b.first.click(timeout=5000); shot(p, f"{lang}-product-closer", 1800)
        a = p.get_by_role("link", name="Ask about this product" if en else "اسأل عن هذا المنتج")
        if a.count(): a.first.click(timeout=5000); p.wait_for_timeout(2500); shot(p, f"{lang}-product-ask")
    step("product", product)
    def form():
        go(p, L + "/reservation?service=veterinary"); p.evaluate("scrollTo(0,innerHeight*0.6)"); b = p.locator("main form button[type=submit], main form button").last
        b.click(timeout=5000); shot(p, f"{lang}-form-empty", 900); say("empty form", p.locator("main").inner_text()[:1500])
        say("first refused box", p.evaluate("()=>{const i=document.querySelector('main form :invalid');return i?[i.name,i.validationMessage]:'none'}"))
        f = p.locator("main form"); boxes = f.locator("input:visible"); vals = ["Test Tester", "12", "Test area"]
        for i, v in enumerate(vals): boxes.nth(i).fill(v)
        for s in range(f.locator("select").count()): f.locator("select").nth(s).select_option(index=1)
        b.click(timeout=5000); shot(p, f"{lang}-form-badphone", 1200); say("bad phone", p.locator("main").inner_text()[:1500])
        boxes.nth(1).fill("0000000000"); b.click(timeout=5000); shot(p, f"{lang}-form-refused", 3500); say("request stopped here, so what does the page say", p.locator("main").inner_text()[:1500])
    step("form", form)

def bosta(p, lang):
    pre = "" if lang == "en" else "/ar"
    for path in ("/", "/operators"):
        go(p, (pre + path).rstrip("/") or "/"); step(path, lambda: slow(p, f"{lang}-{path.strip('/') or 'home'}", 0.6, 40))
    go(p, pre or "/"); step("speed", lambda: fps(p, "home"))
    def touch():
        go(p, pre or "/"); b = p.locator("button:visible"); n = b.count(); say("buttons", [x[:40] for x in b.all_inner_texts()][:40])
        for i in range(min(n, 14)):
            try: b.nth(i).click(timeout=2500); shot(p, f"{lang}-press-{i:02d}", 700)
            except Exception as e: say("press", i, str(e)[:100])
            if urlsplit(p.url).path.rstrip("/") != pre: go(p, pre or "/")
    step("touch", touch)

with sync_playwright() as pw:
    kw = {"headless": True}
    if device["engine"] == "chromium": kw["args"] = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    for lang in ("en", "ar"):
        br = getattr(pw, device["engine"]).launch(**kw); ctx = context(pw, br, {"locale": {"ar": "ar-SY", "en": "en-GB"}[lang]}); p = ctx.new_page()
        p.on("pageerror", lambda e: say("script error", str(e)[:200]))
        step("all " + lang, lambda: globals()[app](p, lang)); br.close()
print(f"{dev}: {k[0]} pictures, {len([n for n in notes if n[0] == 'stuck'])} stuck, {round(time.time() - T0)} s")

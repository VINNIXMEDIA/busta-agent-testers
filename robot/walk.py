"""Walks slowly through a website's story and tries what a visitor would touch. Same gate as site.py:
every request that is not a GET is stopped in this browser, so a pressed form never reaches the site.
  python3 robot/walk.py APP DEVICE"""
import re, json, os, sys, time
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(f"{HERE}/site.py").read().rsplit("sys.path.insert(0, HERE); main()", 1)[0]
exec(compile(src, "site.py", "exec"))
PART = {l.split('=')[0]: l.split('=')[1].strip() for l in open(f"{HERE}/walk.txt") if '=' in l}.get("part", "")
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

def hanoon_end(p, lang):
    en = lang == "en"; L = f"/{lang}"
    go(p, L); ids = p.evaluate("[...document.querySelectorAll('main [id]')].map(e=>e.id+' '+Math.round((e.getBoundingClientRect().top+scrollY)/innerHeight*10)/10)"); say("places", ids)
    def rest():
        y = p.evaluate("()=>{const b=document.querySelector('#boarding');return b?(b.getBoundingClientRect().bottom+scrollY):0}"); p.evaluate(f"scrollTo({{top:{y},behavior:'instant'}})"); p.wait_for_timeout(2500)
        for i in range(34):
            shot(p, f"{lang}-end-{i:02d}"); a = p.evaluate("scrollY")
            p.evaluate("scrollTo({top:scrollY+innerHeight*0.5,behavior:'instant'})"); p.wait_for_timeout(900)
            if p.evaluate("scrollY") <= a + 2: break
    step("rest", rest)
    def name():
        go(p, L); t = p.locator("#night input, main input").first; t.scroll_into_view_if_needed(); p.wait_for_timeout(1800); shot(p, f"{lang}-name-0")
        t.tap() if device.get("base", "").startswith(("Pixel", "iP")) else t.click(); t.press_sequentially("Luna" if en else "لونا", delay=120); shot(p, f"{lang}-name-1", 2600)
        t.fill("Princess Buttercup" if en else "أميرة الياسمين الصغيرة"); shot(p, f"{lang}-name-2", 2600); say("box and most letters", p.evaluate("()=>{const i=document.querySelector('#night input,main input');return [i.maxLength,i.name]}"))
        b = p.get_by_role("button", name="Go on with the request" if en else "تابع"); say("go on", b.count())
        if b.count(): b.first.click(timeout=5000); p.wait_for_timeout(3000); shot(p, f"{lang}-name-goes-on"); say("form then holds", p.url.split("?")[-1][:120], p.evaluate("[...document.querySelectorAll('main form input,main form select,main form textarea')].map(i=>[i.name,i.value,i.required,i.type,i.autocomplete,i.inputMode])"))
    step("name", name)
    def eyes():
        go(p, L); p.evaluate("scrollTo({top:innerHeight*1.6,behavior:'instant'})"); p.wait_for_timeout(1500); b = p.get_by_role("button", name="Cat green" if en else "أخضر"); say("eyes", b.count())
        if b.count(): b.first.click(timeout=5000); shot(p, f"{lang}-eyes", 900)
    step("eyes", eyes)
    def still():
        b = p.get_by_role("button", name="Stop the motion" if en else "أوقف الحركة")
        if b.count(): b.first.click(timeout=5000); p.wait_for_timeout(1500); shot(p, f"{lang}-stopped"); p.evaluate("document.querySelector('#walking').scrollIntoView({behavior:'instant'})"); shot(p, f"{lang}-stopped-walk", 2500)
    step("still", still)

def hanoon_both(p, lang):
    hanoon_end(p, lang); hanoon(p, lang)
    def marks():
        go(p, f"/{lang}/reservation?service=veterinary"); b = p.locator("main form button[type=submit], main form button").last; b.click(timeout=5000); p.wait_for_timeout(1500)
        say("marked boxes", p.evaluate("[...document.querySelectorAll('main form [aria-invalid=true]')].map(i=>i.name)"), "focus", p.evaluate("(document.activeElement||{}).name||''"), p.locator("main form").inner_text()[:900]); p.evaluate("scrollTo(0,innerHeight*0.45)"); shot(p, f"{lang}-marks", 700)
        f = p.locator("main form").locator("input:visible"); f.nth(1).fill("12"); f.nth(1).press("Tab"); p.wait_for_timeout(700); shot(p, f"{lang}-short-phone"); say("short phone", p.locator("main form").inner_text()[:500])
    step("marks", marks)

def hanoon_name(p, lang):
    en = lang == "en"; L = f"/{lang}"; size = "()=>({w:innerWidth,h:innerHeight,vh:visualViewport&&visualViewport.height,dpr:devicePixelRatio,y:Math.round(scrollY),canvas:[...document.querySelectorAll('canvas')].map(c=>{const r=c.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height),c.width,c.height]})})"
    def name():
        go(p, L); t = p.locator("#night input, main input").first; t.scroll_into_view_if_needed(); p.wait_for_timeout(3500); t.click(); t.press_sequentially("Luna" if en else "لونا", delay=120); shot(p, f"{lang}-luna", 2600); shot(p, f"{lang}-luna-later", 6000); say("sizes", p.evaluate(size))
        t.fill("Princess Buttercup" if en else "أميرة الياسمين الصغيرة"); shot(p, f"{lang}-princess", 2600); shot(p, f"{lang}-princess-later", 6000)
        p.evaluate("document.activeElement.blur()"); p.evaluate("scrollBy({top:-innerHeight*0.15,behavior:'instant'})"); shot(p, f"{lang}-princess-up", 4000); say("sizes", p.evaluate(size))
    step("name", name)
    for w in ("walking", "veterinary"):
        def scene(w=w): go(p, L + "#" + w); shot(p, f"{lang}-{w}", 3000)
        step(w, scene)
    def pages():
        for w in ("/contact", "/about", "/faq", "/product/cat-backpack", "/reservation?product=cat-backpack", "/vets", "/no-such"): go(p, L + w); shot(p, f"{lang}{w.split('?')[0].replace('/', '-')[:16]}", 1200)
    step("pages", pages)

def hanoon_jump(p, lang):
    L = f"/{lang}"
    for w in ("walking", "veterinary", "boarding"):
        def jump(w=w):
            go(p, L); p.wait_for_timeout(1500); p.evaluate("scrollTo({top:innerHeight*1.6,behavior:'instant'})"); p.wait_for_timeout(1500)
            a = p.locator(f"nav a[href='#{w}']").last; a.click(timeout=6000); shot(p, f"{lang}-jump-{w}", 5500)
            say("after the press", w, p.evaluate("(w)=>{const s=document.querySelector('#'+w),h=s.querySelector('h2'),r=h.getBoundingClientRect();let o=1,e=h;while(e){o*=+getComputedStyle(e).opacity;e=e.parentElement}return {y:Math.round(scrollY),section:Math.round(s.getBoundingClientRect().top),headingTop:Math.round(r.top),seen:o,h:innerHeight}}", w))
        step("jump " + w, jump)
    def menu():
        go(p, L + "/faq"); p.get_by_role("button", name=re.compile("Menu|Services|القائمة|الخدمات")).first.click(timeout=5000); p.wait_for_timeout(900)
        a = p.get_by_role("link", name=re.compile("^(Walking|المشي)$")).first; say("menu leads to", a.get_attribute("href")); a.click(timeout=5000); shot(p, f"{lang}-menu-jump", 6500); say("then", p.url)
    step("menu", menu)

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

def bosta_more(p, lang):
    pre = "" if lang == "en" else "/ar"
    for path in ("/", "/operators"):
        def one(path=path):
            go(p, (pre + path).rstrip("/") or "/"); shot(p, f"{lang}-{path.strip('/') or 'home'}-rest", 6000)
            for i in range(p.locator("details").count()): p.evaluate(f"document.querySelectorAll('details')[{i}].open=true")
            say("answers", path, p.evaluate("[...document.querySelectorAll('details')].map(d=>d.innerText)")); p.locator("details").first.scroll_into_view_if_needed(); shot(p, f"{lang}-answers", 1500)
        step(path, one)
    def ticket():
        go(p, pre or "/"); a = p.locator("a[href*='play.google']").nth(2); a.scroll_into_view_if_needed(); p.wait_for_timeout(2500); shot(p, f"{lang}-ticket"); b = a.bounding_box(); say("ticket link", a.inner_text(), b)
        p.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2); p.mouse.down(); p.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2 + 60, steps=8); shot(p, f"{lang}-ticket-pulled", 300); p.keyboard.press("Escape"); p.mouse.move(5, 5, steps=5); p.mouse.up(); shot(p, f"{lang}-ticket-after", 1200); say("after", p.url)
    step("ticket", ticket)
    def seats():
        go(p, pre or "/"); r = p.locator("input[type=radio]"); r.nth(1).scroll_into_view_if_needed(); r.nth(1).check(force=True); shot(p, f"{lang}-deck", 1200)
        say("seats that can be chosen", p.evaluate("document.querySelectorAll('main button').length"))
    step("seats", seats)
    def dark():
        go(p, pre or "/"); b = p.get_by_role("button", name="Switch to dark theme" if lang == "en" else "داكن")
        if not b.count() or not b.first.is_visible(): p.locator("header button").last.click(timeout=4000); p.wait_for_timeout(600); b = p.locator("header button:visible")
        b.first.click(timeout=4000); p.wait_for_timeout(800); p.evaluate("scrollTo(0,0)")
        for i in range(5): shot(p, f"{lang}-dark-{i}", 900); p.evaluate("scrollBy(0,innerHeight*1.1)")
    step("dark", dark)
    for path in ("/cancellation", "/delete-account"): step(path, lambda path=path: (go(p, pre + path), say(path, p.locator("main").inner_text()[:2500])))

def bosta_two(p, lang):
    # Second look, at a person's pace: only pages the site itself links to, and a rest between them.
    pre = "" if lang == "en" else "/ar"; rest = lambda a=4000: p.wait_for_timeout(a)
    wide = "()=>({w:innerWidth,page:document.documentElement.scrollWidth,seen:visualViewport?Math.round(visualViewport.width):0,out:[...document.querySelectorAll('header *,main *,footer *')].filter(e=>{const r=e.getBoundingClientRect(),o=getComputedStyle(e);return r.width>0&&o.position!='fixed'&&e.children.length==0&&(e.textContent||'').trim()&&(r.right>innerWidth+4||r.left<-4)}).slice(0,6).map(e=>e.textContent.trim().slice(0,40))})"
    empty = "()=>{let n=0,all=0;const w=document.createTreeWalker(document.querySelector('main'),4);while(w.nextNode()){const t=w.currentNode,s=t.textContent.trim();if(!s)continue;const e=t.parentElement,r=e.getBoundingClientRect();if(r.bottom<60||r.top>innerHeight||!r.width)continue;all+=s.length;let o=1,q=e;while(q){o*=+getComputedStyle(q).opacity;q=q.parentElement}if(o>.35)n+=s.length}return [n,all]}"
    links = []
    def home():
        nonlocal links
        try: go(p, pre or "/")
        except Exception: say("no answer from the site, so this machine stops at once"); os._exit(0)
        rest(2500); shot(p, f"{lang}-home-rest"); say("first screen", p.evaluate("[...document.querySelectorAll('h1,h1~p,main a,main button')].filter(e=>e.getBoundingClientRect().top<innerHeight&&e.getBoundingClientRect().width).map(e=>e.innerText.trim()).slice(0,14)")); say("width", "home", p.evaluate(wide))
        links = p.evaluate("[...document.querySelectorAll('header a,footer a,main a')].map(a=>[a.innerText.trim().slice(0,50),a.href.slice(0,140)])"); say("links", links)
        slow(p, f"{lang}-home", 0.6, 34)
        ds = p.locator("main details"); say("answers", p.evaluate("[...document.querySelectorAll('main details')].map(d=>d.textContent.trim().slice(0,420))"))
        if ds.count(): ds.first.scroll_into_view_if_needed(); rest(700); ds.first.locator("summary").click(timeout=3000); shot(p, f"{lang}-answers", 900)
    step("home", home)
    def fast():
        p.evaluate("scrollTo({top:0,behavior:'instant'})"); rest(1500); r = []
    step("fast", fast)
    def ops():
        rest(); go(p, pre + "/operators"); rest(2500); shot(p, f"{lang}-operators-rest"); say("width", "operators", p.evaluate(wide)); r = []
        for i in range(9):
            p.evaluate("scrollBy({top:innerHeight,behavior:'instant'})"); p.wait_for_timeout(70); r.append(p.evaluate(empty)); shot(p, f"{lang}-operators-fast-{i}")
            if p.evaluate("scrollY+innerHeight>=document.documentElement.scrollHeight-4"): break
        say("letters seen right after a fast scroll, operators", r)
        p.evaluate("scrollTo({top:0,behavior:'instant'})"); rest(1200); slow(p, f"{lang}-operators", 0.6, 24)
        say("operators text", p.locator("main").inner_text()[:2600]); say("operators links", p.evaluate("[...document.querySelectorAll('main a')].map(a=>[a.innerText.trim().slice(0,60),a.href.slice(0,120)])")); say("form", p.evaluate("[...document.querySelectorAll('main input,main textarea,main select')].map(i=>[i.name,i.type,i.required])"))
    step("operators", ops)
    def again():
        rest(); go(p, pre or "/"); r = []
        for i in range(16):
            p.evaluate("scrollBy({top:innerHeight,behavior:'instant'})"); p.wait_for_timeout(70); r.append(p.evaluate(empty)); shot(p, f"{lang}-fast-{i:02d}")
            if p.evaluate("scrollY+innerHeight>=document.documentElement.scrollHeight-4"): break
        say("letters seen right after a fast scroll", r)
    step("again", again)
    def ticket():
        t = p.get_by_text(re.compile("Drag to tear|اسحب")).first
        if not t.count(): say("ticket", "no such words"); return
        t.scroll_into_view_if_needed(); p.wait_for_timeout(2500); b = t.bounding_box(); shot(p, f"{lang}-ticket"); x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
        for d in (12, 60, 140):
            p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x, y + d, steps=8); p.wait_for_timeout(250); n = t.bounding_box(); say("ticket pulled", d, "moved", n and round(n["y"] - b["y"])); shot(p, f"{lang}-ticket-{d}"); p.mouse.move(x, y, steps=4); p.mouse.up(); p.wait_for_timeout(900)
            if urlsplit(p.url).netloc != "bostaapp.com": say("left to", p.url[:80]); break
    if device["engine"] and lang == "en": step("ticket", ticket)
    def menu():
        go(p, pre or "/"); b = p.locator("header button:visible"); say("top buttons", b.evaluate_all("x=>x.map(b=>[b.innerText.trim(),b.getAttribute('aria-label')])"))
        b.last.click(timeout=4000); shot(p, f"{lang}-menu", 1000); say("width", "menu", p.evaluate(wide))
    step("menu", menu)
    def small():
        done = set()
        for t, h in links:
            u = urlsplit(h)
            if u.netloc not in ("bostaapp.com", "www.bostaapp.com") or u.path.rstrip("/") in ("", "/ar", "/operators", "/ar/operators") or u.path in done or not (u.path.startswith("/ar/") == (lang == "ar")) or len(done) > 5: continue
            done.add(u.path); rest(); go(p, u.path); shot(p, f"{lang}{u.path.replace('/ar', '').replace('/', '-')[:20]}"); say("small page", u.path, p.title(), p.evaluate(wide), p.locator("main").inner_text()[:1500], p.evaluate("getComputedStyle(document.querySelector('main p')).fontSize"))
    step("small", small)

def baseet(p, lang):
    from acts import SAY
    more = {"en": ["I design a logo and menu for Test Cafe for 800 euros, two rounds of changes, ready by 1 March", "I rent my flat to Omar for 1,250 euros a month from 1 February"], "nl": ["Ik ontwerp een logo en menu voor Test Cafe voor 800 euro, twee rondes, klaar op 1 maart", "Ik verhuur mijn huis aan Omar voor 1.250 per maand", "Ik heb mijn broer 2.000 geleend"], "ar": ["أصمم شعاراً لمقهى تجريبي بـ 800 يورو وجاهز في 1 آذار", "أؤجر شقتي لعمر بـ 1250 يورو بالشهر"]}[lang]
    early = "()=>({text:(document.body.innerText||'').trim().length,boxes:document.querySelectorAll('header,nav,main,footer,[class*=sk]').length,title:document.title,lang:document.documentElement.lang})"
    def first():
        p.goto(url + "/", wait_until="commit", timeout=45000); t = time.time()
        for _ in range(60):
            g = p.evaluate(early)
            if g["text"] > 40 or g["boxes"] > 1: break
            p.wait_for_timeout(100)
        say("first sight", round(time.time() - t, 1), g); shot(p, f"{lang}-home-first"); p.wait_for_timeout(600); shot(p, f"{lang}-home-soon"); p.wait_for_timeout(3500); shot(p, f"{lang}-home"); say("own language", p.evaluate("[document.documentElement.lang,document.title,(document.querySelector('h1')||{}).innerText]"))
        slow(p, f"{lang}-story", 0.6, 26)
    step("first", first)
    p.context.add_init_script(f"try{{localStorage.setItem('lang',{json.dumps(lang)})}}catch(e){{}}")
    def skip():
        c = p.context.browser.new_context(viewport=p.viewport_size, locale=lang); q = c.new_page(); q.route("**/*", lambda r: r.continue_() if r.request.method in ("GET", "HEAD", "OPTIONS") else r.abort())
        q.goto(url + "/", wait_until="domcontentloaded"); q.wait_for_timeout(500); q.mouse.click(200, 300); q.wait_for_timeout(350); k[0] += 1; q.screenshot(path=f"{OUT}/{k[0]:03d}-{lang}-skipped.jpg", type="jpeg", quality=70); c.close()
    step("skip", skip)
    def talk():
        go(p, "/")
        for i, x in enumerate(more + SAY[lang]):
            p.fill("#find", x); p.wait_for_timeout(700); g = p.locator(".got").first; say("sentence", x, g.inner_text().replace("\n", " | ")[:700] if g.count() else "no answer")
            if i < 4: p.locator("#find").scroll_into_view_if_needed(); shot(p, f"{lang}-say-{i}")
    step("talk", talk)
    def door():
        b = p.locator(".gt button.go")
        if b.count(): b.first.click(timeout=5000); p.wait_for_timeout(900); shot(p, f"{lang}-start"); d = p.locator("[role=dialog] button.go"); d.last.click(timeout=4000) if d.count() else None; p.wait_for_timeout(2500); shot(p, f"{lang}-start-after"); say("start leads to", p.url, p.locator("body").inner_text()[:500])
    step("door", door)
    for path in ("/login", "/register", "/password-reset", "/verify-email", "/contact", "/report", "/confirm/not-a-real-link", "/no-such-page", "/write/999999999", "/write", "/prices", "/plans", "/terms-and-conditions", "/privacy-policy"):
        def one(path=path):
            p.goto(url + path, wait_until="commit", timeout=45000); t = time.time(); g = {}
            for _ in range(70):
                g = p.evaluate(early)
                if g["text"] > 40: break
                if _ == 3: shot(p, f"{lang}{path.replace('/', '-')[:18]}-early")
                p.wait_for_timeout(100)
            w = round(time.time() - t, 1); p.wait_for_timeout(1500); shot(p, f"{lang}{path.replace('/', '-')[:18]}"); say("page", path, w, p.url.replace(url, ""), p.title(), p.evaluate("Math.max(0,document.documentElement.scrollWidth-innerWidth)"), p.locator("body").inner_text()[:420])
        step(path, one)

with sync_playwright() as pw:
    kw = {"headless": True}
    if device["engine"] == "chromium": kw["args"] = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    for lang in site["langs"]:
        br = getattr(pw, device["engine"]).launch(**kw); ctx = context(pw, br, {"locale": {"ar": "ar-SY", "en": "en-GB", "nl": "nl-NL"}[lang]}); p = ctx.new_page()
        p.on("pageerror", lambda e: say("script error", str(e)[:200]))
        step("all " + lang, lambda: globals()[app + (PART if app + PART in globals() else "")](p, lang)); br.close()
print(f"{dev}: {k[0]} pictures, {len([n for n in notes if n[0] == 'stuck'])} stuck, {round(time.time() - T0)} s")

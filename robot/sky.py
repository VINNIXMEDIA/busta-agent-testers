"""Looks at one drawing on a public page in WebKit and Chromium: where a name in the sky lands. Only GET leaves the browser.
  python3 robot/sky.py DEVICE OUT"""
import sys, json, os
from playwright.sync_api import sync_playwright
D = {"iphone-x": ("webkit", "iPhone X"), "iphone-15-pro-max": ("webkit", "iPhone 15 Pro Max"), "iphone-16": ("webkit", "iPhone 15"), "ipad-mini": ("webkit", "iPad Mini"), "ipad-pro": ("webkit", "iPad Pro 11"), "mac-safari": ("webkit", "Desktop Safari"), "pixel-7": ("chromium", "Pixel 7")}
dev, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); engine, base = D[dev]; URL = "https://hanoun.hdragency.com"; notes = []
SPY = """(()=>{const P=CanvasRenderingContext2D.prototype,L=window.__L=[];for(const n of ['setTransform','scale','fillText','clearRect','arc']){const f=P[n];P[n]=function(...a){if(this.canvas.className==='stage__sky'&&L.length<4000){if(n!=='arc'||window.__arc!==0){const m=this.getTransform();L.push([n,a.map(x=>typeof x==='number'?Math.round(x*100)/100:String(x)),[m.a,m.d,m.e,m.f].map(x=>Math.round(x*100)/100),this.font,this.textAlign]);if(n==='arc')window.__arc=0}}if(n==='clearRect')window.__arc=1;return f.apply(this,a)}}})()"""
SIZE = "()=>({w:innerWidth,h:innerHeight,dpr:devicePixelRatio,y:Math.round(scrollY),canvas:[...document.querySelectorAll('canvas')].map(c=>{const r=c.getBoundingClientRect(),s=getComputedStyle(c);return [c.className,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height),c.width,c.height,s.transform,s.zoom,s.opacity]})})"
INK = "()=>{const c=document.querySelector('.stage__sky'),q=document.createElement('canvas');q.width=c.width;q.height=c.height;const x=q.getContext('2d');x.drawImage(c,0,0);const d=x.getImageData(0,0,q.width,q.height).data;let a=1e9,b=-1,e=1e9,f=-1;for(let j=0;j<q.height;j+=3)for(let i=0;i<q.width;i+=3)if(d[(j*q.width+i)*4+3]>90){a=Math.min(a,i);b=Math.max(b,i);e=Math.min(e,j);f=Math.max(f,j)}return {left:a/q.width,right:b/q.width,top:e/q.height,bottom:f/q.height}}"
with sync_playwright() as pw:
    kw = {"args": ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]} if engine == "chromium" else {}
    br = getattr(pw, engine).launch(**kw)
    for lang, short, long in (("en", "Luna", "Princess Buttercup"), ("ar", "لونا", "أميرة الياسمين الصغيرة")):
        ctx = br.new_context(**{k: v for k, v in pw.devices[base].items() if k != "default_browser_type"}, locale="ar-SY" if lang == "ar" else "en-GB"); p = ctx.new_page()
        p.route("**/*", lambda r: r.continue_() if r.request.method in ("GET", "HEAD", "OPTIONS") else r.abort()); p.add_init_script(SPY)
        p.on("pageerror", lambda e: notes.append(["script error", str(e)[:200]]))
        p.goto(f"{URL}/{lang}", wait_until="domcontentloaded", timeout=45000); p.wait_for_timeout(3500)
        t = p.locator("#night input").first; t.scroll_into_view_if_needed(); p.wait_for_timeout(4000)
        for n, name in enumerate((short, long)):
            t.fill(name); p.wait_for_timeout(4000)
            p.screenshot(path=f"{out}/{dev}-{lang}-{n}.jpg", type="jpeg", quality=74, scale="css"); p.evaluate("window.__L.length=0"); p.wait_for_timeout(700)
            for k in range(3): p.wait_for_timeout(900); p.screenshot(path=f"{out}/{dev}-{lang}-{n}-{k}.jpg", type="jpeg", quality=50, scale="css")
            notes.append([dev, lang, name, p.evaluate(SIZE), p.evaluate(INK), p.evaluate("window.__L.slice(0,9)")])
        p.goto("about:blank"); p.goto(f"{URL}/{lang}#walking", wait_until="load", timeout=45000); p.wait_for_timeout(4500)
        p.screenshot(path=f"{out}/{dev}-{lang}-link.jpg", type="jpeg", quality=70, scale="css"); notes.append([dev, lang, "link", p.evaluate("()=>({scene:document.documentElement.dataset.scene,top:Math.round(document.getElementById('walking').getBoundingClientRect().top),h:innerHeight})")])
        p.goto(f"{URL}/{lang}/product/cat-backpack", wait_until="load", timeout=45000); p.wait_for_timeout(2500); p.screenshot(path=f"{out}/{dev}-{lang}-price.jpg", type="jpeg", quality=70, scale="css")
        ctx.close()
        if dev.startswith("ipad"):
            ctx = br.new_context(**{k: v for k, v in pw.devices[base].items() if k != "default_browser_type"}, reduced_motion="reduce"); p = ctx.new_page()
            p.route("**/*", lambda r: r.continue_() if r.request.method in ("GET", "HEAD", "OPTIONS") else r.abort())
            p.goto(f"{URL}/{lang}", wait_until="domcontentloaded", timeout=45000); p.wait_for_timeout(3000); t = p.locator("#night input").first; t.scroll_into_view_if_needed(); t.fill(short); p.wait_for_timeout(3500)
            p.screenshot(path=f"{out}/{dev}-{lang}-calm.jpg", type="jpeg", quality=74, scale="css"); ctx.close()
    br.close()
json.dump(notes, open(f"{out}/{dev}.json", "w"), ensure_ascii=False, indent=1)
for n in notes: print(json.dumps(n, ensure_ascii=False))

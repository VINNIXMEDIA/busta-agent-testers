"""Swipe lab 2: do swipes scroll inside the app under test, with and without screen recording? No model."""
import subprocess, time, io, re, os, xml.etree.ElementTree as E
from PIL import Image, ImageChops
APP = os.environ["APP_ID"]

def adb(*a, t=60, raw=False):
    try:
        r = subprocess.run(["adb", *a], capture_output=True, timeout=t)
        return r.stdout if raw else (r.stdout + r.stderr).decode(errors="replace").strip()
    except subprocess.TimeoutExpired:
        return b"" if raw else "TIMEOUT"

def shot():
    im = Image.open(io.BytesIO(adb("exec-out", "screencap", "-p", raw=True))).convert("L")
    w, h = im.size
    return im.crop((0, int(h * .12), w, int(h * .85)))

def moved(a, b):
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > 24 else 0).resize((108, 192))
    return round(100 * sum(1 for v in d.getdata() if v) / (108 * 192), 1)

def nodes():
    adb("shell", "uiautomator dump /data/local/tmp/lab.xml")
    x = adb("exec-out", "cat", "/data/local/tmp/lab.xml", raw=True)
    try: return list(E.fromstring(x).iter("node"))
    except Exception: return []

def tap(*names):
    for n in nodes():
        t = (n.get("content-desc") or "") + "|" + (n.get("text") or "")
        if any(re.search(rf"(^|\||\n){re.escape(k)}($|\||\n)", t) for k in names):
            a = list(map(int, re.findall(r"\d+", n.get("bounds"))))
            adb("shell", "input", "tap", str((a[0] + a[2]) // 2), str((a[1] + a[3]) // 2)); time.sleep(6); return True
    return False

W, H = map(int, re.findall(r"(\d+)x(\d+)", adb("shell", "wm", "size"))[-1])
x, hi, lo = W // 2, int(H * .30), int(H * .72)
API = adb("shell", "getprop", "ro.build.version.sdk")
print("LAB2 size", W, H, "api", API, flush=True)
adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1"); time.sleep(20)
for step in (("Skip", "تخطي", "تخطّي"), ("Don’t allow", "Deny", "رفض", "عدم السماح"), ("Don’t allow", "Deny", "رفض", "عدم السماح"), ("Account", "حسابي", "الحساب")):
    print("LAB2 tap", step[0], tap(*step), flush=True)
print("LAB2 scrollable nodes:", [(n.get("class", "").split(".")[-1], n.get("bounds")) for n in nodes() if n.get("scrollable") == "true"], flush=True)

def swipe(ms, up=True):
    a, b = (lo, hi) if up else (hi, lo)
    adb("shell", "input", "swipe", *map(str, (x, a, x, b, ms)))
def motion(up=True, steps=8, pause=.05):
    a, b = (lo, hi) if up else (hi, lo)
    seq = [f"input motionevent DOWN {x} {a}"] + [f"input motionevent MOVE {x} {a + (b - a) * i // steps}" for i in range(1, steps + 1)] + [f"input motionevent UP {x} {b}"]
    adb("shell", f"; sleep {pause}; ".join(seq))
def roll(up=True):
    adb("shell", "input", "mouse", "scroll", str(x), str((hi + lo) // 2), "--axis", f"VSCROLL,{-5 if up else 5}")
G = {"swipe-300": lambda u: swipe(300, u), "swipe-800": lambda u: swipe(800, u), "swipe-2000": lambda u: swipe(2000, u), "motionevent": motion}

def series(label):
    for name, go in G.items():
        r = []
        for u in (True, False):
            a = shot(); t = time.time(); go(u); dt = time.time() - t; time.sleep(3); r.append(f"{moved(a, shot())}% ({dt:.1f}s)")
        print(f"LAB2 {label} {name}: up {r[0]} down {r[1]}", flush=True)
    a = shot(); time.sleep(3); print(f"LAB2 {label} control: {moved(a, shot())}%", flush=True)
    print(f"LAB2 {label} load", adb("shell", "cat", "/proc/loadavg"), flush=True)

adb("logcat", "-c")
series("app rec=off")
adb("shell", "settings put system show_touches 1")
rec = subprocess.Popen(["adb", "shell", "screenrecord --size 720x1280 --bit-rate 4000000 --time-limit 180 /data/local/tmp/r.mp4"])
time.sleep(4); series("app rec=on"); rec.terminate(); adb("shell", "pkill -INT screenrecord")
a = shot(); adb("shell", "input", "swipe", str(x), "5", str(x), str(int(H * .7)), "400"); time.sleep(3)
print("LAB2 shade over app:", moved(a, shot()), flush=True); adb("shell", "cmd", "statusbar", "collapse")
log = adb("logcat", "-d", t=90)
for pat in ("stale", "Dropped event", "Dropping event", "ANR in", "Skipped \\d+ frames", "Davey"):
    print("LAB2 logcat", pat, len(re.findall(pat, log)), flush=True)
adb("shell", "am", "start", "-W", "-a", "android.settings.SETTINGS"); time.sleep(8); series("settings after app")

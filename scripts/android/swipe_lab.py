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
def labels(ns):
    return [((n.get("content-desc") or n.get("text") or "").replace("\n", " / "))[:28] for n in ns if (n.get("content-desc") or n.get("text"))][:26]
def settle(tag):
    """Answer system permission prompts with their last button, then say what is on the screen."""
    for _ in range(5):
        ns = nodes(); pk = {n.get("package") for n in ns}
        if any("permissioncontroller" in (k or "") for k in pk):
            btn = [n for n in ns if n.get("class", "").endswith("Button") and "RadioButton" not in n.get("class", "")][-1]
            q = list(map(int, re.findall(r"\d+", btn.get("bounds")))); adb("shell", "input", "tap", str((q[0]+q[2])//2), str((q[1]+q[3])//2))
            print("LAB2", tag, "answered a permission prompt", flush=True); time.sleep(6); continue
        break
    ns = nodes(); print("LAB2", tag, "package", {n.get("package") for n in ns}, labels(ns), flush=True)
adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1"); time.sleep(20)
settle("start"); print("LAB2 skip", tap("Skip", "تخطي", "تخطّي"), flush=True); time.sleep(4); settle("home")

def swipe(ms, up=True):
    a, b = (lo, hi) if up else (hi, lo)
    adb("shell", "input", "swipe", *map(str, (x, a, x, b, ms)))
def motion(up=True, steps=8, pause=.05):
    a, b = (lo, hi) if up else (hi, lo)
    seq = [f"input motionevent DOWN {x} {a}"] + [f"input motionevent MOVE {x} {a + (b - a) * i // steps}" for i in range(1, steps + 1)] + [f"input motionevent UP {x} {b}"]
    adb("shell", f"; sleep {pause}; ".join(seq))
def roll(up=True):
    adb("shell", "input", "mouse", "scroll", str(x), str((hi + lo) // 2), "--axis", f"VSCROLL,{-5 if up else 5}")
def finger(up=True, steps=10):
    """The same drag as kernel touch events, i.e. what a real finger sends (tool type FINGER). Needs adb root."""
    dev = None; found = []
    for blk in adb("shell", "getevent -lp").split("add device")[1:]:
        m = re.search(r"(/dev/input/event\d+)", blk); nm = re.search(r'name:\s+"([^"]+)"', blk)
        if m and nm and "ABS_MT_POSITION_X" in blk:
            found.append((nm.group(1), m.group(1), int(re.search(r"ABS_MT_POSITION_X.*?max (\d+)", blk).group(1)), int(re.search(r"ABS_MT_POSITION_Y.*?max (\d+)", blk).group(1))))
    # the main display's touch screen is ..._multi_touch_1 (or the only one there is)
    main = [f for f in found if f[0].endswith("multi_touch_1")] or found[:1]
    if main: _, dev, mx, my = main[0]
    if not finger.told: finger.told = True; print("LAB2 touch devices", len(found), "using", main[:1], flush=True)
    if not dev: return print("LAB2 no touch device", flush=True)
    a, b = (lo, hi) if up else (hi, lo)
    X = x * mx // W; Y = lambda v: v * my // H
    e = lambda t, c, v: f"sendevent {dev} {t} {c} {v}"
    q = [e(3, 47, 0), e(3, 57, 7), e(3, 53, X), e(3, 54, Y(a)), e(3, 58, 80), e(1, 330, 1), e(0, 0, 0)]
    for i in range(1, steps + 1): q += [e(3, 54, Y(a + (b - a) * i // steps)), e(0, 0, 0), "sleep 0.03"]
    q += [e(3, 57, -1), e(1, 330, 0), e(0, 0, 0)]
    adb("shell", "; ".join(q))
finger.told = False
adb("root"); time.sleep(4); adb("wait-for-device")
G = {"swipe-300": lambda u: swipe(300, u), "swipe-800": lambda u: swipe(800, u), "kernel-finger": finger}

def series(label):
    for name, go in G.items():
        r = []
        for u in (True, False):
            a = shot(); t = time.time(); go(u); dt = time.time() - t; time.sleep(3); r.append(f"{moved(a, shot())}% ({dt:.1f}s)")
        print(f"LAB2 {label} {name}: up {r[0]} down {r[1]}", flush=True)
    a = shot(); time.sleep(3); print(f"LAB2 {label} control: {moved(a, shot())}%", flush=True)
    print(f"LAB2 {label} load", adb("shell", "cat", "/proc/loadavg"), flush=True)

adb("logcat", "-c")
series("home")
adb("shell", "am", "start", "-W", "-a", "android.settings.SETTINGS"); time.sleep(8); series("settings (control)")
log = adb("logcat", "-d", t=90)
for pat in ("stale", "Dropped event", "Dropping event", "ANR in", "Skipped \\d+ frames", "Davey"):
    print("LAB2 logcat", pat, len(re.findall(pat, log)), flush=True)

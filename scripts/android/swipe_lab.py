"""Swipe lab: which injected gesture scrolls on this emulator? No model, no app data in the log."""
import subprocess, time, io, re
from PIL import Image, ImageChops

def adb(*a, t=60, raw=False):
    try:
        r = subprocess.run(["adb", *a], capture_output=True, timeout=t)
        return r.stdout if raw else (r.stdout + r.stderr).decode(errors="replace").strip()
    except subprocess.TimeoutExpired:
        return b"" if raw else "TIMEOUT"

def shot():
    im = Image.open(io.BytesIO(adb("exec-out", "screencap", "-p", raw=True))).convert("L")
    w, h = im.size
    return im.crop((0, int(h * .12), w, int(h * .9)))

def moved(a, b):
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > 24 else 0)
    return round(100 * sum(1 for v in d.resize((108, 192)).getdata() if v) / (108 * 192), 1)

size = re.findall(r"(\d+)x(\d+)", adb("shell", "wm", "size"))[-1]
W, H = map(int, size)
x, y1, y2 = W // 2, int(H * .75), int(H * .25)
print("LAB size", W, H, "api", adb("shell", "getprop", "ro.build.version.sdk"), "load", adb("shell", "cat", "/proc/loadavg"), flush=True)

def motion(steps, pause):
    seq = [f"input motionevent DOWN {x} {y1}"]
    for i in range(1, steps + 1):
        seq.append(f"input motionevent MOVE {x} {y1 + (y2 - y1) * i // steps}")
    seq.append(f"input motionevent UP {x} {y2}")
    return adb("shell", f"; sleep {pause}; ".join(seq))

M = {
    "swipe-300": lambda: adb("shell", "input", "swipe", *map(str, (x, y1, x, y2, 300))),
    "swipe-1500": lambda: adb("shell", "input", "swipe", *map(str, (x, y1, x, y2, 1500))),
    "touchscreen-swipe-600": lambda: adb("shell", "input", "touchscreen", "swipe", *map(str, (x, y1, x, y2, 600))),
    "draganddrop-1000": lambda: adb("shell", "input", "draganddrop", *map(str, (x, y1, x, y2, 1000))),
    "motionevent-6": lambda: motion(6, 0.05),
    "page-down": lambda: adb("shell", "input", "keyevent", "KEYCODE_PAGE_DOWN"),
}
def dump():
    adb("shell", "uiautomator dump /data/local/tmp/lab.xml")

def settings():
    adb("shell", "am", "force-stop", "com.android.settings")
    adb("shell", "am", "start", "-W", "-a", "android.settings.SETTINGS")
    time.sleep(8)

for pre in ("clean", "after-dump"):
    for name, go in M.items():
        settings()
        if pre == "after-dump": dump()
        a = shot(); t = time.time(); out = go(); dt = time.time() - t
        time.sleep(3); b = shot()
        print(f"LAB settings {pre} {name}: changed={moved(a, b)}% took={dt:.1f}s out={out[:80]!r}", flush=True)
settings(); a = shot(); time.sleep(4); print("LAB control, no gesture: changed=", moved(a, shot()), flush=True)
a = shot(); adb("shell", "input", "swipe", str(x), "5", str(x), str(int(H * .7)), "400"); time.sleep(3)
print("LAB shade-swipe: changed=", moved(a, shot()), flush=True)
adb("shell", "cmd", "statusbar", "collapse"); time.sleep(2)
print("LAB a11y", adb("shell", "settings get secure enabled_accessibility_services; settings get secure touch_exploration_enabled; settings get secure accessibility_enabled"), flush=True)
print("LAB input", [l.strip() for l in adb("shell", "dumpsys input").splitlines() if re.search(r"DispatchEnabled|DispatchFrozen|TouchStates|InputFilterEnabled", l)][:6], flush=True)
print("LAB load", adb("shell", "cat", "/proc/loadavg"), flush=True)

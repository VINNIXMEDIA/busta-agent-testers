"""Real Safari on an iPhone or iPad simulator (Apple's own iOS, on a Mac of GitHub). Only opens pages and looks.
  python3 robot/ios.py APP "iPhone SE (3rd generation)" UDID"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); app, name, udid = sys.argv[1:4]
site = json.load(open(f"{HERE}/sites.json"))[app]; dev = "sim-" + "".join(c if c.isalnum() else "-" for c in name).strip("-").lower()
OUT = f"results/{app}-{dev}"; os.makedirs(OUT, exist_ok=True); CHECKS = open(f"{HERE}/checks.js").read(); rows = []
sh = lambda *a: subprocess.run(a, capture_output=True, text=True, timeout=90)
driver = None
try:
    from selenium import webdriver
    from selenium.webdriver.safari.options import Options
    o = Options(); o.set_capability("platformName", "iOS"); o.set_capability("safari:useSimulator", True); o.set_capability("safari:deviceUDID", udid)
    driver = webdriver.Safari(options=o); driver.set_page_load_timeout(60)
except Exception as e: rows.append({"tag": "driver", "broken": str(e)[:400]})
def save(): json.dump({"app": app, "device": dev, "engine": "Safari in " + name, "simulated": True, "rows": rows, "stopped": [], "links": {}}, open(f"{OUT}/facts.json", "w"), ensure_ascii=False, indent=1)
t0 = time.time()
if not driver: sh("xcrun", "simctl", "openurl", udid, site["url"]); time.sleep(20)  # wake Safari first
for lang in site["langs"]:
    for path in site["pages"][:8] if app == "baseet" else site.get("ios", site["pages"]):
        if time.time() - t0 > 900: break
        url = site["url"] + path.replace("{lang}", lang); row = {"url": url, "lang": lang, "tag": "page"}; n = len(rows)
        try:
            if driver:
                t = time.time(); driver.get(url)
                if site.get("store") and driver.execute_script(f"return localStorage.getItem('{site['store']}')") != lang:
                    driver.execute_script(f"localStorage.setItem('{site['store']}','{lang}')"); driver.get(url)
                for _ in range(40):
                    if driver.execute_script("return (document.body.innerText||'').trim().length") > 120: break
                    time.sleep(0.5)
                row["textAfter"] = round(time.time() - t, 1); time.sleep(2)
                row.update(driver.execute_script(f"return ({CHECKS})(arguments[0])", lang)); row["at"] = driver.current_url
                h, vh = driver.execute_script("return [document.documentElement.scrollHeight, innerHeight]")
                for i in range(min(7, int(h / vh) + 1)):
                    driver.execute_script(f"scrollTo(0,{i}*innerHeight*0.9)"); time.sleep(1.2); sh("xcrun", "simctl", "io", udid, "screenshot", "--type=jpeg", f"{OUT}/{n:03d}-{i}.jpg")
            else:
                sh("xcrun", "simctl", "openurl", udid, url); time.sleep(14); sh("xcrun", "simctl", "io", udid, "screenshot", "--type=jpeg", f"{OUT}/{n:03d}-0.jpg")
        except Exception as e: row["broken"] = str(e)[:300]
        rows.append(row); save()
save()
if driver: driver.quit()
print(f"{dev}: {len(rows)} visits, driver {'yes' if driver else 'no'}, {sum(1 for r in rows if r.get('broken'))} did not open, {sum(1 for r in rows if r.get('sideways', 0) > 1)} too wide, {round(time.time() - t0)} s")

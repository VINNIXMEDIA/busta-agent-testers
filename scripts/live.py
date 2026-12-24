"""The testers at work, live: every phone, tablet and browser of the rounds running on GitHub, on one page.

Usage: python3 scripts/live.py --setup     # once: makes this computer's key, prints the half you may share
       python3 scripts/live.py             # opens http://127.0.0.1:8766
       python3 scripts/live.py --save <run id> <folder>   # reports and steps of a finished round
       python3 scripts/live.py --demo      # the page with made-up movement, no network

Each phone of a round uploads its newest screenshot, encrypted; the round puts them on the branch
live/<run id> of this repository about five times a minute (.github/actions/live-wall). This page
fetches those branches with plain git and decrypts them here, so it needs git, openssl and Python
3.9, and no GitHub login on a public repository. Android, iPhone, iPad and web testers all show.
A key opens a round only if its public half was in results_readers/ when the round started.
The page answers only on 127.0.0.1 and only shows: it can start, stop or change nothing.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
KEYS = Path.home() / ".mobile-agent-testers"
SAFE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
KEEP = 36 * 3600   # a round older than this leaves the page


def run(cmd, data=None, timeout=90):
    return subprocess.run(cmd, input=data, capture_output=True, check=True, timeout=timeout).stdout


def public_half(pem):
    return run(["openssl", "pkey", "-in", str(pem), "-pubout"])


def fingerprint(public_pem):
    body = b"".join(line for line in public_pem.splitlines() if b"-----" not in line)
    return hashlib.sha256(base64.b64decode(body)).hexdigest()[:16]


def setup():
    KEYS.mkdir(mode=0o700, exist_ok=True)
    pem = KEYS / "live.pem"
    if not pem.exists():
        pem.touch(mode=0o600)
        pem.write_bytes(run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072"]))
        pem.chmod(0o600)
        print(f"Made this computer's key: {pem} (it stays here, never send it)")
    print("The public half, safe to share. It goes in results_readers/ before a round starts:\n")
    print(public_half(pem).decode())


class Wall:
    """What the page shows. frames[(run, persona)] = {"meta", "jpg", "v"}"""

    def __init__(self, repo, remote):
        self.repo, self.remote = str(repo), remote
        self.lock = threading.Lock()
        self.runs, self.frames, self.tips, self.blobs, self.secrets = {}, {}, {}, {}, {}
        self.note, self.beat = "Looking for a round", 0
        self.keys = {}
        for pem in sorted(KEYS.glob("*.pem")) if KEYS.is_dir() else []:
            try:
                self.keys[fingerprint(public_half(pem))] = pem
            except (subprocess.SubprocessError, OSError, ValueError):
                pass
        try:
            info = json.loads((ROOT / "personas.json").read_text(encoding="utf-8"))
            self.people = {p["id"]: p for p in info}
        except (OSError, ValueError, KeyError, TypeError):
            self.people = {}

    def git(self, *args, **kw):
        return run(["git", "-C", self.repo, *args], **kw)

    def open_frame(self, sealed):
        """Decrypts one phone's frame; None when none of our keys opens it."""
        box = json.loads(sealed)
        for print_, wrapped in box["keys"].items():
            if print_ not in self.keys:
                continue
            if wrapped not in self.secrets:
                self.secrets[wrapped] = run(["openssl", "pkeyutl", "-decrypt", "-inkey", str(self.keys[print_]),
                                             "-pkeyopt", "rsa_padding_mode:oaep"], base64.b64decode(wrapped))
            # the secret on a pipe of its own: never on a command line, where `ps` shows it
            r, w = os.pipe()
            os.write(w, self.secrets[wrapped] + b"\n")
            os.close(w)
            with tempfile.TemporaryFile() as f:
                f.write(base64.b64decode(box["data"]))
                f.seek(0)
                try:
                    out = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-md", "sha256", "-pass", f"fd:{r}"],
                                         stdin=f, capture_output=True, check=True, pass_fds=(r,), timeout=30).stdout
                finally:
                    os.close(r)
            return json.loads(out)
        return None

    def save(self, rid, out):
        """Writes a round's reports and steps to a folder: <out>/<tester>/report.md, findings.json, NN.jpg"""
        self.git("fetch", "-q", "--no-tags", "--depth", "1", self.remote, f"+refs/heads/live/{rid}:refs/live/{rid}")
        for line in self.git("ls-tree", "-r", f"refs/live/{rid}", "packs/").decode().splitlines():
            head, name = line.split("\t")
            who = Path(name).stem
            pack = self.open_frame(self.git("cat-file", "blob", head.split()[2])) if SAFE.match(who) else None
            if not pack:
                continue
            d = Path(out) / who
            d.mkdir(parents=True, exist_ok=True)
            for f, key in (("report.md", "report"), ("findings.json", "findings")):
                if pack.get(key):
                    (d / f).write_text(pack[key], encoding="utf-8")
            for step, b64 in pack["steps"].items():
                if step.isdigit():
                    (d / f"{step}.jpg").write_bytes(base64.b64decode(b64))
            print(f"{who}: {len(pack['steps'])} steps, {'report' if pack.get('report') else 'no report'}")

    def poll(self):
        refs = {}
        for line in self.git("ls-remote", self.remote, "refs/heads/live/*").decode().splitlines():
            sha, ref = line.split("\t")
            rid = ref.rsplit("/", 1)[1]
            if rid.isdigit():
                refs[rid] = sha
        changed = {r: s for r, s in refs.items() if self.tips.get(r) != s}
        if changed:
            self.git("fetch", "-q", "--no-tags", "--depth", "1", self.remote,
                     *(f"+refs/heads/live/{r}:refs/live/{r}" for r in changed))
        for rid, sha in changed.items():
            when = int(self.git("log", "-1", "--format=%ct", f"refs/live/{rid}"))
            self.tips[rid] = sha
            if time.time() - when > KEEP:
                continue
            state = json.loads(self.git("show", f"refs/live/{rid}:state.json"))
            locked = 0
            for line in self.git("ls-tree", "-r", f"refs/live/{rid}", "frames/").decode().splitlines():
                head, name = line.split("\t")
                blob, who = head.split()[2], Path(name).stem
                if not SAFE.match(who) or self.blobs.get((rid, who)) == blob:
                    continue
                frame = self.open_frame(self.git("cat-file", "blob", blob))
                self.blobs[(rid, who)] = blob
                if frame is None:
                    locked += 1
                    continue
                jpg = base64.b64decode(frame["image"]) if frame.get("image") else None
                with self.lock:
                    self.frames[(rid, who)] = {"meta": frame["meta"], "jpg": jpg, "v": blob[:10]}
            state["at"], state["locked"] = when, locked
            with self.lock:
                self.runs[rid] = state
        self.note = "" if self.runs else "Looking for a round"
        self.beat = time.time()

    def watch(self):
        while True:
            try:
                self.poll()
            except (subprocess.SubprocessError, OSError, ValueError, KeyError) as e:
                self.note = f"GitHub did not answer, trying again ({type(e).__name__})"
            time.sleep(4)

    def view(self):
        testers, rounds = [], []
        with self.lock:
            runs, frames = dict(self.runs), dict(self.frames)
        for rid, st in sorted(runs.items(), key=lambda x: x[0]):
            rounds.append({"run": rid, "app": st.get("app"), "done": bool(st.get("done")), "at": st["at"], "locked": st["locked"]})
            jobs = {}
            builds = {}
            for j in st.get("jobs", []):
                m = re.match(r"^(android|ios|web) \(([A-Za-z0-9_-]+)[,)]", j["name"])
                if m:
                    jobs[(m[1], m[2])] = j
                elif j["name"] in ("build-android", "build-ios"):
                    builds[j["name"][6:]] = j
            for platform in ("android", "ios", "web"):
                for p in st.get("plan", {}).get(platform, []):
                    who = p["persona"]
                    f, j, b = frames.get((rid, who)), jobs.get((platform, who)), builds.get(platform)
                    meta = f["meta"] if f else {}
                    if j and j["status"] == "completed" and j["conclusion"] != "success":
                        state = "failed"
                    elif meta.get("state") == "done" or (j and j["status"] == "completed"):
                        state = "done"
                    elif st.get("done"):
                        state = "failed"
                    elif j and j["status"] == "in_progress":
                        state = meta.get("state") or "starting"
                    elif b and b["status"] == "completed" and b["conclusion"] != "success":
                        state = "failed"
                    elif b and b["status"] != "completed":
                        state = "building"
                    else:
                        state = "waiting"
                    person = self.people.get(who, {})
                    testers.append({"run": rid, "id": who, "app": st.get("app"), "platform": platform,
                                    "device": p.get("device") or p.get("simulator"), "locale": p.get("locale"), "theme": p.get("theme"),
                                    "state": state, "shots": meta.get("shots", 0), "score": meta.get("score"), "issues": meta.get("issues", []),
                                    "at": meta.get("at"), "v": f["v"] if f and f["jpg"] else None,
                                    "profile": person.get("profile", ""), "goal": person.get("goal", "")})
        return {"testers": testers, "rounds": rounds, "note": self.note, "beat": self.beat, "keys": len(self.keys), "now": time.time()}

    def jpg(self, rid, who):
        with self.lock:
            f = self.frames.get((rid, who))
        return f["jpg"] if f else None


class Demo(Wall):
    """The page with made-up testers, on the open-source app's screenshots of dashboard/demo-data."""

    def __init__(self):
        super().__init__(ROOT, "")
        shots = sorted((ROOT / "dashboard/demo-data").glob("*/*/results/*/*.png"))
        self.sets = {}
        for s in shots:
            self.sets.setdefault(s.parent, []).append(s)
        self.sets = [v for v in self.sets.values() if len(v) > 3]
        crew = {"khaled", "samer", "fadi", "sven", "minjun"}
        panel, site = {"rami", "salma", "bilal", "hala"}, {"tom", "amelie", "lena", "arjun"}
        self.start = time.time()
        for n, (app, pick) in enumerate((("Passenger app", lambda i: i not in crew | panel | site), ("Crew app", crew.__contains__),
                                         ("Company panel", panel.__contains__), ("Website", site.__contains__)), 1):
            plan = {}
            for i, p in self.people.items():
                if pick(i):
                    d = p["device"]
                    plan.setdefault(p["platform"], []).append({"persona": i, "device": d.get("name") or d.get("simulator"), "locale": p["locale"], "theme": d.get("theme")})
            self.runs[str(n)] = {"app": app, "plan": plan, "jobs": [], "done": False, "at": time.time(), "locked": 0}

    def watch(self):
        while True:
            t = time.time() - self.start
            with self.lock:
                for rid, st in self.runs.items():
                    st["jobs"] = []
                    for platform, people in st["plan"].items():
                        for i, p in enumerate(people):
                            n = int((t + 60 - i * 9) / (3 + i % 3))
                            name = f'{platform} ({p["persona"]}, demo)'
                            if n < 0:
                                st["jobs"].append({"name": name, "status": "queued", "conclusion": None})
                                continue
                            pics = self.sets[(i * 7 + int(rid)) % len(self.sets)]
                            end = n > 40 + i
                            st["jobs"].append({"name": name, "status": "in_progress", "conclusion": None})
                            shot = pics[min(n, 40) % len(pics)]
                            self.frames[(rid, p["persona"])] = {"jpg": shot.read_bytes(), "v": f"{shot.stem}{i}", "meta": {
                                "state": "done" if end else "testing", "shots": min(n, 40) + 1, "at": time.time() * 1000, "score": 7 if end else None,
                                "issues": [{"title": "Made-up finding for the demo", "severity": "minor", "screen": "Settings"}] if end else []}}
            self.note, self.beat = "", time.time()
            time.sleep(1)


def handler(wall):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, kind):
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                         ("Cross-Origin-Resource-Policy", "same-origin"), ("Referrer-Policy", "no-referrer"),
                         ("Content-Security-Policy", "default-src 'none'; img-src 'self'; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            port = self.server.server_port
            if (self.headers.get("Host") or "").lower() not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return self.send(403, b"no", "text/plain")   # a site that points its own name at 127.0.0.1
            path = urlparse(self.path).path
            if path == "/":
                return self.send(200, (ROOT / "dashboard/live.html").read_bytes(), "text/html; charset=utf-8")
            if path == "/state":
                return self.send(200, json.dumps(wall.view(), ensure_ascii=False).encode(), "application/json")
            m = re.match(r"^/frame/(\d+)/([A-Za-z0-9_-]{1,40})$", path)
            body = m and wall.jpg(m[1], m[2])
            if body:
                return self.send(200, body, "image/png" if body[:4] == b"\x89PNG" else "image/jpeg")
            return self.send(404, b"nothing here", "text/plain")
    return H


def main():
    ap = argparse.ArgumentParser(description="The testers at work, live")
    ap.add_argument("--setup", action="store_true", help="make this computer's key and print the public half")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--save", nargs=2, metavar=("RUN", "FOLDER"), help="write a round's reports and steps to a folder, then stop")
    a = ap.parse_args()
    if a.setup:
        return setup()
    wall = Demo() if a.demo else Wall(ROOT, a.remote)
    if not a.demo and not wall.keys:
        sys.exit("No key on this computer yet: python3 scripts/live.py --setup")
    if a.save:
        return wall.save(*a.save)
    server = ThreadingHTTPServer(("127.0.0.1", a.port), handler(wall))
    threading.Thread(target=wall.watch, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"The testers, live: {url}\nLeave this running. Ctrl+C stops the page, never the round.", flush=True)
    if not a.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

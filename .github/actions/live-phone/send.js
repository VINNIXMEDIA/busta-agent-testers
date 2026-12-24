// Every few seconds: is there a newer screenshot or report in results/<persona>/? Then shrink it,
// encrypt it and replace this phone's one "live-<persona>" upload. Nothing readable leaves the job.
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { sealer } = require("./seal.js");
const { DefaultArtifactClient } = require(path.join(process.env.LIVE_TMP, "node_modules", "@actions/artifact"));

const persona = process.env.PERSONA, tmp = process.env.LIVE_TMP, root = process.env.GITHUB_WORKSPACE;
const dir = path.join(root, "results", persona), name = `live-${persona}`;
const client = new DefaultArtifactClient();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function look() {
  let shots = [], findings = null, report = false;
  try { shots = fs.readdirSync(dir).filter((f) => /^\d{1,4}\.png$/.test(f)).sort((a, b) => parseInt(a) - parseInt(b)); } catch {}
  try { findings = JSON.parse(fs.readFileSync(path.join(dir, "findings.json"), "utf8")); } catch {}
  try { report = fs.existsSync(path.join(dir, "report.md")); } catch {}
  const issues = Array.isArray(findings?.issues) ? findings.issues.slice(0, 40).map((i) => ({ title: String(i?.title ?? "").slice(0, 200), severity: String(i?.severity ?? "").toLowerCase().slice(0, 12), screen: String(i?.screen ?? "").slice(0, 80) })) : [];
  return { shot: shots.at(-1), shots: shots.length, state: findings ? "done" : report ? "report" : shots.length ? "testing" : "starting", score: typeof findings?.score === "number" ? findings.score : null, issues };
}

(async () => {
  const seal = sealer(root);
  let last = "", sent = false;
  const end = Date.now() + 118 * 60000;
  while (Date.now() < end) {
    const stop = fs.existsSync(path.join(tmp, "stop"));
    try {
      const now = look();
      const key = `${now.shot}|${now.shots}|${now.state}`;
      if (key !== last) {
        const meta = { persona, app: process.env.LIVE_APP, platform: process.env.LIVE_PLATFORM, device: process.env.DEVICE_NAME, at: Date.now(), ...now };
        let image = null;
        if (now.shot) {
          const small = path.join(tmp, "frame.jpg");
          execFileSync("python3", ["scripts/live_frame.py", path.join(dir, now.shot), small], { cwd: root, stdio: "ignore", timeout: 20000 });
          image = fs.readFileSync(small).toString("base64");
        }
        const file = path.join(tmp, `${persona}.json`);
        fs.writeFileSync(file, seal(Buffer.from(JSON.stringify({ meta, image }))));
        if (sent) await client.deleteArtifact(name).catch(() => {});
        await client.uploadArtifact(name, [file], tmp, { retentionDays: 1, compressionLevel: 1 });
        sent = true;
        last = key;
      }
    } catch (e) { console.log(String(e?.message || e).slice(0, 200)); }
    if (stop) break;
    await sleep(5000);
  }
  // At the end, once: the report and every step, small, so the whole visit can be read back
  try {
    const steps = {};
    for (const f of fs.readdirSync(dir).filter((f) => /^\d{1,4}\.png$/.test(f)).slice(0, 150)) {
      const small = path.join(tmp, "step.jpg");
      try {
        execFileSync("python3", ["scripts/live_frame.py", path.join(dir, f), small], { cwd: root, stdio: "ignore", timeout: 20000 });
        steps[f.slice(0, -4)] = fs.readFileSync(small).toString("base64");
      } catch {}
    }
    const read = (f) => { try { return fs.readFileSync(path.join(dir, f), "utf8").slice(0, 200000); } catch { return null; } };
    const file = path.join(tmp, "pack", `${persona}.json`);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, seal(Buffer.from(JSON.stringify({ report: read("report.md"), findings: read("findings.json"), steps }))));
    await client.uploadArtifact(`pack-${persona}`, [file], path.dirname(file), { retentionDays: 1, compressionLevel: 1 });
  } catch (e) { console.log(String(e?.message || e).slice(0, 200)); }
  fs.writeFileSync(path.join(tmp, "stopped"), "");
  process.exit(0);
})().catch((e) => { console.log(String(e?.message || e)); process.exit(0); });

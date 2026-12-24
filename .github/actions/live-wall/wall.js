const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const env = process.env, tmp = path.join(env.RUNNER_TEMP, "wall"), repo = path.join(tmp, "repo");
const token = env.INPUT_TOKEN, branch = `live/${env.GITHUB_RUN_ID}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const git = (...a) => execFileSync("git", ["-C", repo, ...a], { stdio: ["ignore", "pipe", "ignore"], timeout: 60000, env: { ...env, GIT_AUTHOR_NAME: "live wall", GIT_AUTHOR_EMAIL: "noreply@github.com", GIT_COMMITTER_NAME: "live wall", GIT_COMMITTER_EMAIL: "noreply@github.com", GIT_CONFIG_COUNT: "1", GIT_CONFIG_KEY_0: `http.${env.GITHUB_SERVER_URL}/.extraheader`, GIT_CONFIG_VALUE_0: `AUTHORIZATION: basic ${Buffer.from(`x-access-token:${token}`).toString("base64")}` } }).toString().trim();

async function jobs() {
  const all = [];
  for (let page = 1; page < 4; page++) {
    const r = await fetch(`${env.GITHUB_API_URL}/repos/${env.GITHUB_REPOSITORY}/actions/runs/${env.GITHUB_RUN_ID}/attempts/${env.GITHUB_RUN_ATTEMPT}/jobs?per_page=100&page=${page}`, { headers: { authorization: `Bearer ${token}`, accept: "application/vnd.github+json" } });
    if (!r.ok) throw new Error(`jobs ${r.status}`);
    const j = (await r.json()).jobs;
    all.push(...j);
    if (j.length < 100) break;
  }
  return all.map((j) => ({ name: j.name, status: j.status, conclusion: j.conclusion, started: j.started_at }));
}

(async () => {
  for (const d of ["frames", "packs"]) fs.mkdirSync(path.join(repo, d), { recursive: true });
  execFileSync("npm", ["install", "--silent", "--no-audit", "--no-fund", "--ignore-scripts", "--prefix", tmp, "@actions/artifact@2.3.2"], { stdio: "ignore", timeout: 120000 });
  const { DefaultArtifactClient } = require(path.join(tmp, "node_modules", "@actions/artifact"));
  const client = new DefaultArtifactClient();
  process.stdout.write = () => true;   // the client prints a line per call; ours go to stderr
  git("init", "-q");
  const plan = JSON.parse(env.INPUT_PLAN), seen = {};
  let list = [], checked = 0, calm = 0, done = false, pushed = "", pushes = 0;
  while (true) {
    const t0 = Date.now();
    if (t0 - checked > 25000) {
      checked = t0;
      try {
        list = await jobs();
        const others = list.filter((j) => j.name !== env.LIVE_JOB_NAME);
        calm = others.length && others.every((j) => j.status === "completed") ? calm + 1 : 0;
        done = calm >= 3;   // the testers' jobs appear a moment after the build ends
      } catch (e) { console.error(String(e.message)); }
    }
    try {
      const { artifacts } = await client.listArtifacts({ latest: true });
      await Promise.all(artifacts.filter((a) => /^(live|pack)-/.test(a.name) && seen[a.name] !== a.id).map(async (a) => {
        try {
          const to = path.join(tmp, "in", String(a.id));
          await client.downloadArtifact(a.id, { path: to });
          const who = a.name.slice(5);
          if (!/^[a-z0-9_-]{1,40}$/i.test(who)) return;
          fs.copyFileSync(path.join(to, `${who}.json`), path.join(repo, a.name.startsWith("pack-") ? "packs" : "frames", `${who}.json`));
          fs.rmSync(to, { recursive: true, force: true });
          seen[a.name] = a.id;
        } catch {}   // replaced while we read it: the next round has the newer one
      }));
      const state = { run: env.GITHUB_RUN_ID, app: env.INPUT_APP, plan, jobs: list, done };
      const body = JSON.stringify(state);
      const mark = body + JSON.stringify(seen);
      if (mark !== pushed) {
        fs.writeFileSync(path.join(repo, "state.json"), body);
        git("add", "-A");
        const commit = git("commit-tree", git("write-tree"), "-m", "Live view, encrypted frames");
        git("push", "-q", "--force", `${env.GITHUB_SERVER_URL}/${env.GITHUB_REPOSITORY}`, `${commit}:refs/heads/${branch}`);
        pushed = mark;
        pushes++;
      }
    } catch (e) { console.error(String(e?.message || e).split("\n")[0].slice(0, 160)); }
    if (done) break;
    await sleep(Math.max(2000, 12000 - (Date.now() - t0)));
  }
  console.error(`Live view ended: ${Object.keys(seen).filter((n) => n.startsWith("live-")).length} testers seen, ${pushes} updates`);
})().catch((e) => { console.error(`Live view stopped: ${String(e?.message || e).split("\n")[0]}`); });

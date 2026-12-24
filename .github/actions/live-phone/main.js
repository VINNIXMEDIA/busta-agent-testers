// Starts send.js in the background and returns at once. The live view never fails a test.
const { spawn, execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
try {
  const tmp = path.join(process.env.RUNNER_TEMP, "live");
  fs.mkdirSync(tmp, { recursive: true });
  execFileSync("npm", ["install", "--silent", "--no-audit", "--no-fund", "--ignore-scripts", "--prefix", tmp, "@actions/artifact@2.3.2"], { stdio: "ignore", timeout: 120000 });
  const log = fs.openSync(path.join(tmp, "send.log"), "a");
  spawn(process.execPath, [path.join(__dirname, "send.js")], {
    detached: true, stdio: ["ignore", log, log], cwd: process.env.GITHUB_WORKSPACE,
    env: { ...process.env, LIVE_TMP: tmp, LIVE_APP: process.env.INPUT_APP || "" },
  }).unref();
  console.log("Live view: on");
} catch (e) {
  console.log("::notice::Live view: off for this tester (the test itself goes on)");
}

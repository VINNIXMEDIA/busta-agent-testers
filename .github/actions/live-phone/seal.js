// The page's readers hold the private halves of results_public.pem and results_readers/*.pem.
// One random secret per job, wrapped once for each reader; every frame is then AES-256-CBC in the
// format of `openssl enc -pbkdf2`, so the page needs nothing but openssl.
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

function readers(root) {
  const dir = path.join(root, "results_readers");
  const files = [path.join(root, "results_public.pem")];
  if (fs.existsSync(dir)) for (const f of fs.readdirSync(dir).sort()) if (f.endsWith(".pem")) files.push(path.join(dir, f));
  return files.filter((f) => fs.existsSync(f)).map((f) => crypto.createPublicKey(fs.readFileSync(f)));
}
const print = (key) => crypto.createHash("sha256").update(key.export({ type: "spki", format: "der" })).digest("hex").slice(0, 16);

exports.sealer = function sealer(root) {
  const secret = crypto.randomBytes(32).toString("hex");
  const keys = {};
  for (const k of readers(root)) {
    keys[print(k)] = crypto.publicEncrypt({ key: k, padding: crypto.constants.RSA_PKCS1_OAEP_PADDING, oaepHash: "sha1" }, Buffer.from(secret)).toString("base64");
  }
  if (!Object.keys(keys).length) throw new Error("no reader");
  return (buffer) => {
    const salt = crypto.randomBytes(8);
    const d = crypto.pbkdf2Sync(secret, salt, 10000, 48, "sha256");
    const c = crypto.createCipheriv("aes-256-cbc", d.subarray(0, 32), d.subarray(32));
    return JSON.stringify({ keys, data: Buffer.concat([Buffer.from("Salted__"), salt, c.update(buffer), c.final()]).toString("base64") });
  };
};

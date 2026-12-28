#!/usr/bin/env python3
"""Deploy site/ to Cloudflare Worker + KV and bind prompt.lyyhome.cv.

Auth: custom.cloudflare surrogate (same pattern as cf_api.py); the real token
is never read, printed, or written anywhere.
"""
import base64, hashlib, json, os, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

ACCOUNT = "8595c61366aaaa5554add9bc3d8174d9"
ZONE = "9c393fb52932b27c5371b2f35e7171ed"
HOSTNAME = "prompt.lyyhome.cv"
SCRIPT = "prompt-site"
KV_ID = "cc986acba44848b6bb3fa8fc8a9acf46"  # prompt-site-assets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")

WORKER_JS = """
const TYPES = {html:"text/html; charset=utf-8",json:"application/json; charset=utf-8",
xml:"application/xml; charset=utf-8",txt:"text/plain; charset=utf-8",
js:"text/javascript; charset=utf-8",css:"text/css; charset=utf-8",svg:"image/svg+xml",
webp:"image/webp",jpg:"image/jpeg",jpeg:"image/jpeg",png:"image/png",gif:"image/gif"};
// 反爬：/data/*.json 数据接口须过 Turnstile（勾一次换 30 分钟通行 cookie），
// 页面/预渲染分类页/robots/llms 不拦，SEO 面保持开放。限速用内存计数，不烧 KV。
const PASS_COOKIE = 'ts_pass_prompt';
const PASS_TTL = 1800;
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
async function passSig(env, exp) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode('prompt-pass:' + env.TURNSTILE_SECRET),
    { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64u(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(String(exp))));
}
async function passCookieValid(req, env) {
  if (!(env && env.TURNSTILE_SECRET)) return false;
  const m = (req.headers.get('cookie') || '').match(new RegExp(PASS_COOKIE + '=([0-9]+)\\.([A-Za-z0-9_-]+)'));
  if (!m) return false;
  const exp = Number(m[1]);
  if (!exp || exp < Math.floor(Date.now() / 1000)) return false;
  return m[2] === await passSig(env, exp);
}
async function spaceSyncOk(req, env) {
  // 空间版内部同步通道：后端动作带 x-space-sync-key 头，与 Worker secret 比对。
  // 密钥只存 Worker secret 与空间后端配置，不进前端/GitHub；无密钥照常 403。
  const given = req.headers.get('x-space-sync-key') || '';
  if (!given || !(env && env.SPACE_SYNC_KEY)) return false;
  const enc = new TextEncoder();
  const [a, b] = await Promise.all([
    crypto.subtle.digest('SHA-256', enc.encode(given)),
    crypto.subtle.digest('SHA-256', enc.encode(env.SPACE_SYNC_KEY))]);
  const x = new Uint8Array(a), y = new Uint8Array(b);
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}
async function siteverify(req, env) {
  const token = req.headers.get('x-turnstile-token') || '';
  if (!token || !(env && env.TURNSTILE_SECRET)) return false;
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ secret: env.TURNSTILE_SECRET, response: token,
        remoteip: req.headers.get('cf-connecting-ip') || undefined }) });
    const j = await r.json();
    return j.success === true;
  } catch { return false; }
}
const hits = new Map();
function rateOk(req, bucket, limit, windowMs) {
  const ip = req.headers.get('cf-connecting-ip') || 'unknown';
  const k = bucket + ':' + ip, now = Date.now();
  let a = hits.get(k);
  if (!a || now - a[0] > windowMs) { a = [now, 0]; hits.set(k, a); }
  a[1]++;
  if (hits.size > 5000) hits.clear();
  return a[1] <= limit;
}
const jresp = (obj, status, extra) => new Response(JSON.stringify(obj), { status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...(extra || {}) } });
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    let path = decodeURIComponent(url.pathname);
    if (path === '/api/verify' && req.method === 'POST') {
      if (!rateOk(req, 'verify', 30, 600000)) return jresp({ error: 'too many' }, 429);
      if (await passCookieValid(req, env)) return jresp({ ok: true }, 200);
      if (!(await siteverify(req, env))) return jresp({ error: '人机验证没通过' }, 403);
      const exp = Math.floor(Date.now() / 1000) + PASS_TTL;
      const val = exp + '.' + await passSig(env, exp);
      return jresp({ ok: true }, 200, { 'set-cookie':
        PASS_COOKIE + '=' + val + '; Path=/; Max-Age=' + PASS_TTL + '; HttpOnly; Secure; SameSite=Lax' });
    }
    if (path.startsWith('/data/') && path.endsWith('.json')) {
      if (!rateOk(req, 'data', 600, 600000)) return jresp({ error: '请求太频繁，歇一会再试' }, 429);
      if (!(await spaceSyncOk(req, env)) && !(await passCookieValid(req, env)))
        return jresp({ error: 'need_verify', need_verify: true }, 403);
    }
    const candidates = path === "/" ? ["/index.html"]
      : path.endsWith("/") ? [path + "index.html"]
      : [path, path + "/index.html", path + ".html"];
    for (const key of candidates) {
      const body = await env.ASSETS.get(key, {type: "arrayBuffer"});
      if (body) {
        const ext = key.split(".").pop().toLowerCase();
        return new Response(body, {headers: {
          "content-type": TYPES[ext] || "application/octet-stream",
          "cache-control": ext === "json" ? "private, max-age=3600, stale-while-revalidate=86400"
            : ext === "html" ? "public, max-age=300" : "public, max-age=3600",
          "x-content-type-options": "nosniff",
        }});
      }
    }
    return new Response("404 Not Found", {status: 404, headers: {"content-type": "text/plain; charset=utf-8"}});
  }
};
"""

def call(method, path, data=None, content_type="application/json"):
    url = "https://api.cloudflare.com/client/v4" + path
    req = urllib.request.Request(url, data=data, method=method)
    if data:
        req.add_header("Content-Type", content_type)
    add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return read_json_response(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:2000]
        raise SystemExit(f"{method} {path} -> HTTP {e.code}: {body}")

def main():
    files = []
    for dirpath, _, names in os.walk(SITE):
        for fn in sorted(names):
            full = os.path.join(dirpath, fn)
            key = "/" + os.path.relpath(full, SITE).replace(os.sep, "/")
            files.append((key, full))
    print(f"{len(files)} files, {sum(os.path.getsize(f) for _, f in files)/1e6:.1f} MB")
    # Incremental: only upload files whose hash changed since last deploy,
    # to stay well under the Workers KV free daily write limit (1000/day).
    # --full forces re-uploading everything; --dry-run only reports.
    manifest_path = os.path.join(ROOT, ".deploy-manifest.json")
    old_hashes = {}
    if os.path.exists(manifest_path) and "--full" not in sys.argv:
        try:
            old_hashes = json.load(open(manifest_path))
        except Exception:
            old_hashes = {}
    hashes = {}
    changed = []
    for key, full in files:
        h = hashlib.sha256(open(full, "rb").read()).hexdigest()
        hashes[key] = h
        if old_hashes.get(key) != h:
            changed.append((key, full))
    print(f"changed {len(changed)}/{len(files)} files")
    if "--dry-run" in sys.argv:
        for key, _ in changed:
            print(" would upload", key)
        return
    files = changed

    # 1) upload files to KV in batches
    batch, batch_bytes = [], 0
    def flush(batch):
        if not batch:
            return
        payload = json.dumps(batch).encode()
        r = call("PUT", f"/accounts/{ACCOUNT}/storage/kv/namespaces/{KV_ID}/bulk", payload)
        print("kv bulk", len(batch), "keys, success:", r.get("success"))
    for key, full in files:
        raw = open(full, "rb").read()
        item = {"key": key, "value": base64.b64encode(raw).decode(), "base64": True}
        batch.append(item); batch_bytes += len(item["value"])
        if batch_bytes > 8_000_000:
            flush(batch); batch, batch_bytes = [], 0
    flush(batch)

    # 1b) delete stale KV keys (old categories/data from previous site version)
    keep = set(hashes)  # all site files, not just changed ones
    existing, cursor = [], ""
    while True:
        q = f"/accounts/{ACCOUNT}/storage/kv/namespaces/{KV_ID}/keys?limit=1000"
        if cursor:
            q += "&cursor=" + cursor
        r = call("GET", q)
        existing += [k["name"] for k in (r.get("result") or [])]
        cursor = ((r.get("result_info") or {}).get("cursor") or "")
        if not cursor:
            break
    stale = [k for k in existing if k not in keep]
    print("kv existing", len(existing), "stale", len(stale), stale[:10])
    for i in range(0, len(stale), 500):
        r = call("DELETE", f"/accounts/{ACCOUNT}/storage/kv/namespaces/{KV_ID}/bulk",
                 json.dumps(stale[i:i + 500]).encode())
        print("kv delete stale", len(stale[i:i + 500]), "success:", r.get("success"))

    json.dump(hashes, open(manifest_path, "w"))
    print("manifest saved", len(hashes), "files")

    # 2) upload worker script (multipart)
    boundary = "----promptsiteboundary7f3a"
    metadata = {"main_module": "worker.js", "compatibility_date": "2025-06-04",
                "bindings": [{"type": "kv_namespace", "name": "ASSETS", "namespace_id": KV_ID}],
                "keep_bindings": ["secret_text"]}
    body = b""
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
    body += json.dumps(metadata).encode() + b"\r\n"
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode()
    body += WORKER_JS.encode() + f"\r\n--{boundary}--\r\n".encode()
    r = call("PUT", f"/accounts/{ACCOUNT}/workers/scripts/{SCRIPT}", body,
             f"multipart/form-data; boundary={boundary}")
    print("worker upload success:", r.get("success"), (r.get("result") or {}).get("id"))

    # 3) bind custom domain (creates its own DNS record; root domain untouched)
    existing = call("GET", f"/accounts/{ACCOUNT}/workers/domains")
    mine = [d for d in (existing.get("result") or []) if d.get("hostname") == HOSTNAME]
    print("existing domain binding:", mine)
    if mine and mine[0].get("service") == SCRIPT:
        print("already bound to this worker")
        return
    r = call("PUT", f"/accounts/{ACCOUNT}/workers/domains", json.dumps({
        "zone_id": ZONE, "hostname": HOSTNAME, "service": SCRIPT,
        "environment": "production"}).encode())
    print("domain bind success:", r.get("success"), json.dumps(r.get("result"))[:500])

if __name__ == "__main__":
    main()

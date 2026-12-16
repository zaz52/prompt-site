#!/usr/bin/env python3
"""Deploy site/ to Cloudflare Worker + KV and bind prompt.lyyhome.cv.

Auth: custom.cloudflare surrogate (same pattern as cf_api.py); the real token
is never read, printed, or written anywhere.
"""
import base64, json, os, sys, urllib.request, urllib.error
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
js:"text/javascript; charset=utf-8",css:"text/css; charset=utf-8",svg:"image/svg+xml"};
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    let path = decodeURIComponent(url.pathname);
    const candidates = path === "/" ? ["/index.html"]
      : path.endsWith("/") ? [path + "index.html"]
      : [path, path + "/index.html", path + ".html"];
    for (const key of candidates) {
      const body = await env.ASSETS.get(key, {type: "arrayBuffer"});
      if (body) {
        const ext = key.split(".").pop().toLowerCase();
        return new Response(body, {headers: {
          "content-type": TYPES[ext] || "application/octet-stream",
          "cache-control": (ext === "html" || ext === "json") ? "public, max-age=300" : "public, max-age=3600",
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
    keep = {key for key, _ in files}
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

    # 2) upload worker script (multipart)
    boundary = "----promptsiteboundary7f3a"
    metadata = {"main_module": "worker.js", "compatibility_date": "2025-06-04",
                "bindings": [{"type": "kv_namespace", "name": "ASSETS", "namespace_id": KV_ID}]}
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

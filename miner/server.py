"""HTTP front for the COA miner. Standard library only.

POST /miner/contract-audit   {"contract": "<contract text and any status facts>"}
GET  /miner/contract-audit?contract=...
GET  /miner/health
Every answered request is appended to /var/log/coa-miner/requests.ndjson (time, input hash,
verdict, and the first 4000 characters of the text) as evidence of live use and for debugging.
"""
import json, os, sys, time, hashlib, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import audit

LOG_DIR = os.environ.get("COA_MINER_LOG", "/var/log/coa-miner")
VERSION = "coa-miner/1.0"

def log(rec):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, "requests.ndjson"), "a") as f: f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

class H(BaseHTTPRequestHandler):
    server_version = VERSION
    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type"); self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS"); self.end_headers()
    def _audit(self, contract, via):
        t0 = time.time(); r = audit(contract)
        r["as_of"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); r["miner"] = VERSION
        log({"t": r["as_of"], "via": via, "sha256": hashlib.sha256(contract.encode()).hexdigest(), "chars": len(contract),
             "verdict": r["verdict"], "engine": r.get("engine"), "text": contract[:4000], "ms": int(1000 * (time.time() - t0)),
             "ua": self.headers.get("User-Agent", "")[:80]})
        self._send(200, r)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path.rstrip("/") == "/miner/health": return self._send(200, {"ok": True, "miner": VERSION})
        if u.path.rstrip("/") == "/miner/contract-audit":
            c = (q.get("contract") or q.get("query") or q.get("q") or [""])[0]
            if not c.strip(): return self._send(400, {"error": "missing 'contract'"})
            return self._audit(c, "GET")
        self._send(404, {"error": "not found"})
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path.rstrip("/") != "/miner/contract-audit": return self._send(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 200_000: return self._send(413, {"error": "body too large (max 200000 bytes)"})
        raw = self.rfile.read(n) if n else b""
        try:
            body = json.loads(raw or b"{}")
        except Exception:
            body = {"contract": raw.decode("utf-8", "replace")}
        c = body.get("contract") or body.get("query") or body.get("prompt") or body.get("text") or ""
        if isinstance(c, (list, dict)): c = json.dumps(c)
        if not str(c).strip(): return self._send(400, {"error": "missing 'contract'"})
        self._audit(str(c), "POST")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8090"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

"""Release Check: decide whether to release a payment, from intelligence bought on Telegraph.

Flow for one check (POST /app/api/check {"contract": "...terms + what happened..."}):
  1. Buy a routed CONTRACT_OBLIGATION_AUDIT_GENERAL audit on Telegraph (the node picks the
     best-ranked miner), paid from this app's escrow (EIP-191 signed, X-PAYMENT, receipt back).
  2. Buy a second, independent audit from a different miner (direct ask, canonical form).
  3. Release only if both say Compliant. Disagreement or any breach -> HOLD, with reasons.
Every paid call returns a Telegraph receipt (receipt_hash, epoch) that the UI links to.
Runs are appended to /var/log/coa-app/runs.ndjson as evidence.
Needs: eth-account (pip). Key: /opt/coa-app/agent.key (testnet only, never leaves the VM).
"""
import json, os, sys, time, uuid, base64, urllib.request, urllib.error, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from eth_account import Account
from eth_account.messages import encode_defunct

NODE = "https://devnode.telegraphprotocol.com"
INTENT = "CONTRACT_OBLIGATION_AUDIT_GENERAL"
SECOND_OPINION = [s.strip() for s in os.environ.get("SECOND_OPINION_MINERS", "6198,6183,6314,6351").split(",") if s.strip()]
KEY = open(os.environ.get("AGENT_KEY", "/opt/coa-app/agent.key")).read().strip()
ACCT = Account.from_key(KEY)
LOG = os.environ.get("APP_LOG", "/var/log/coa-app/runs.ndjson")
HERE = os.path.dirname(os.path.abspath(__file__))

def _post(url, body, headers=None, timeout=170):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try: data = json.loads(raw or b"{}")
        except Exception: data = {"raw": raw[:500].decode("utf-8", "replace")}
        return e.code, dict(e.headers), data

def paid_ask(path, body):
    """One escrow-paid ask. Returns (answer_json, receipt_or_None, error_or_None)."""
    st, _, ch = _post(NODE + path, body)
    if st != 402:
        return None, None, f"expected 402 challenge, got {st}: {str(ch)[:300]}"
    esc = next((a for a in ch.get("accepts", []) if a.get("scheme") == "escrow"), None)
    if not esc:
        return None, None, "node offered no escrow scheme"
    tpl = esc["extra"]["message"]
    import re
    value = re.search(r"Amount:\s*(\d+)\s*uUSDC", tpl).group(1)
    now = int(time.time())
    auth = {"from": ACCT.address.lower(), "to": esc["payTo"], "value": value,
            "validAfter": str(now - 5), "validBefore": str(now + 100), "nonce": str(uuid.uuid4())}
    msg = (tpl.replace("{from}", auth["from"]).replace("{nonce}", auth["nonce"])
              .replace("{validAfter}", auth["validAfter"]).replace("{validBefore}", auth["validBefore"]))
    sig = Account.sign_message(encode_defunct(text=msg), KEY).signature.hex()
    if not sig.startswith("0x"): sig = "0x" + sig
    pay = base64.b64encode(json.dumps({"x402Version": 2, "scheme": "escrow", "network": esc["network"],
                                       "payload": {"signature": sig, "authorization": auth}}).encode()).decode()
    st, hdr, ans = _post(NODE + path, body, {"X-PAYMENT": pay})
    if st != 200:
        return ans, None, f"{st}: {ans.get('reason') or ans.get('error') or str(ans)[:300]}"
    rh = {k.lower(): v for k, v in hdr.items()}.get("x-payment-response")
    receipt = json.loads(base64.b64decode(rh)) if rh else None
    return ans, receipt, None

def verdict_of(ans):
    if not ans: return None
    r = ans.get("result") or {}
    v = r.get("verdict") if isinstance(r, dict) else None
    if not v and isinstance(r, dict):
        v = (r.get("answer") or "")
    v = str(v or "").strip()
    for k in ("Partially compliant", "Non-compliant", "Compliant", "Unclear"):
        if v.lower().startswith(k.lower()): return k
    return v or None

def summary_of(ans):
    r = (ans or {}).get("result") or {}
    if isinstance(r, dict):
        s = r.get("summary") or r.get("reason") or r.get("answer")
        if s: return str(s)[:600]
    return json.dumps(r)[:600]

def decide(a, b):
    va, vb = a["verdict"], b["verdict"]
    if va == "Compliant" and vb == "Compliant":
        return "RELEASE", "Both independent audits found every obligation met."
    if not va or not vb:
        return "HOLD", "One audit could not be obtained, so the payment is held for review."
    if va != vb:
        return "HOLD", f"The two providers disagree ({va} vs {vb}). Held for human review before money moves."
    return "HOLD", f"Both audits say {va}. Do not release until the breach is resolved."

def check(contract):
    t0 = time.time(); run = {"id": str(uuid.uuid4())[:8], "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                             "contract_sha256": hashlib.sha256(contract.encode()).hexdigest(), "audits": []}
    body = {"intent": INTENT, "params": {"contract": contract}}
    ans, rec, err = paid_ask("/engine/v1/ask", body)
    first = {"route": "routed (best-ranked miner)", "miner_id": (ans or {}).get("miner_id"), "miner_name": (ans or {}).get("miner_name"),
             "verdict": verdict_of(ans), "summary": summary_of(ans), "receipt": rec, "error": err,
             "signal_hash": (ans or {}).get("signal_hash")}
    run["audits"].append(first)
    second = None
    for mid in SECOND_OPINION:
        if str(mid) == str(first["miner_id"]): continue
        ans2, rec2, err2 = paid_ask(f"/engine/v1/ask/{mid}", body)
        second = {"route": f"direct second opinion (miner {mid})", "miner_id": (ans2 or {}).get("miner_id") or mid,
                  "miner_name": (ans2 or {}).get("miner_name"), "verdict": verdict_of(ans2), "summary": summary_of(ans2),
                  "receipt": rec2, "error": err2, "signal_hash": (ans2 or {}).get("signal_hash")}
        run["audits"].append(second)
        if not err2: break
    decision, why = decide(first, second or {"verdict": None})
    run.update(decision=decision, why=why, seconds=round(time.time() - t0, 1), payer=ACCT.address)
    run["spent_uusdc"] = sum(int((a.get("receipt") or {}).get("amount_uusdc") or 0) for a in run["audits"])
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a") as f: f.write(json.dumps(run) + "\n")
    except Exception: pass
    return run

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0].rstrip("/")
        if p in ("/app", "/app/index.html"):
            return self._send(200, open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
        if p == "/app/api/health":
            return self._send(200, {"ok": True, "payer": ACCT.address})
        if p == "/app/api/runs":
            try: rows = [json.loads(l) for l in open(LOG)][-20:]
            except Exception: rows = []
            return self._send(200, rows[::-1])
        self._send(404, {"error": "not found"})
    def do_POST(self):
        if self.path.rstrip("/") != "/app/api/check": return self._send(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length") or 0)
        try: c = (json.loads(self.rfile.read(n) or b"{}").get("contract") or "").strip()
        except Exception: c = ""
        if not c: return self._send(400, {"error": "missing contract"})
        if len(c) > 2000: return self._send(400, {"error": "contract text is limited to 2000 characters by the Telegraph intent schema"})
        self._send(200, check(c))

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8095"))), H).serve_forever()

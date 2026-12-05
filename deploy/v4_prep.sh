#!/usr/bin/env bash
# VM, as root:  bash v4_prep.sh <UPLOAD_TOKEN>
# 1) new kit (fine-tuned foundation ec9150..., reference-aware) in /opt/kit2, leaving v3 untouched
# 2) a one-shot upload receiver at https://<host>/upload/<TOKEN> for the v4 package from Colab
set -euo pipefail
TOKEN="$1"; [ ${#TOKEN} -ge 24 ] || { echo "token too short"; exit 1; }
KIT2=/opt/kit2; COMMIT=702b82c
export PATH=$PATH:/usr/local/go/bin HOME=/root GOPATH=/root/go GOCACHE=/root/.cache/go-build
if [ ! -x $KIT2/adapterexec ]; then
  rm -rf $KIT2; git clone -q https://github.com/telegraphprotocol/telegraph-wasm-baseline $KIT2
  cd $KIT2; git checkout -q $COMMIT
  go build -o adapterbuild ./cmd/adapterbuild && go build -o adapterexec ./cmd/adapterexec
  bash scripts/download-foundation.sh foundation 2>&1 | tail -3
fi
cd $KIT2; echo "kit2 at $(git rev-parse --short HEAD); foundation: $(sha256sum foundation/foundation.json | cut -c1-16)"
mkdir -p $KIT2/runs/COA_v4
cat > /opt/coa-upload.py <<PY
import http.server, os, hashlib
T = "$TOKEN"; OUT = "$KIT2/runs/COA_v4/CONTRACT_OBLIGATION_AUDIT.safetensors"
class H(http.server.BaseHTTPRequestHandler):
    def do_PUT(self):
        if self.path != "/upload/" + T: self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length") or 0)
        if not 1_000_000 < n < 10_000_000: self.send_response(413); self.end_headers(); return
        b = self.rfile.read(n); open(OUT + ".tmp", "wb").write(b); os.replace(OUT + ".tmp", OUT)
        self.send_response(200); self.end_headers(); self.wfile.write(("ok sha256 " + hashlib.sha256(b).hexdigest() + "\n").encode())
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8099), H).serve_forever()
PY
cat > /etc/systemd/system/coa-upload.service <<U
[Unit]
Description=one-shot v4 upload receiver
[Service]
ExecStart=/usr/bin/python3 /opt/coa-upload.py
Restart=always
U
systemctl daemon-reload; systemctl restart coa-upload
HOST=$(head -1 /etc/caddy/Caddyfile | awk '{print $1}')
if ! grep -q "handle /upload/\*" /etc/caddy/Caddyfile; then
  python3 - "$HOST" <<'PY'
import sys; h=sys.argv[1]; p="/etc/caddy/Caddyfile"; s=open(p).read()
s=s.replace(h+" {\n", h+" {\n  handle /upload/* {\n    request_body {\n      max_size 10MB\n    }\n    reverse_proxy 127.0.0.1:8099\n  }\n",1); open(p,"w").write(s)
PY
fi
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null && systemctl reload caddy
echo "UPLOAD READY: https://$HOST/upload/<token>"
echo V4_PREP_DONE

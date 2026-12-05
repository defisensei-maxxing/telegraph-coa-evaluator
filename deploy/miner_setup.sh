#!/usr/bin/env bash
# Run on the coa-eval VM as root. Serves the COA miner at https://<host>/miner/* (port 8090),
# next to the evaluator runnables. Idempotent: re-running updates the code.
set -euo pipefail
REF="${1:-main}"
RAW="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF"
D=/opt/coa-miner; mkdir -p $D /var/log/coa-miner
for f in engine.py server.py miner.yaml; do curl -fsSL "$RAW/miner/$f" -o "$D/$f"; done
python3 -c "import sys; sys.path.insert(0,'$D'); import engine; print('engine ok:', engine.audit('Vendor shall deliver X by 2026-01-10. Status as of 2026-01-20: X not yet delivered.')['summary'])"

cat > /etc/systemd/system/coa-miner.service <<EOF
[Unit]
Description=COA contract obligation miner
After=network.target
[Service]
Environment=PORT=8090
ExecStart=/usr/bin/python3 $D/server.py
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable coa-miner >/dev/null 2>&1 || true
systemctl restart coa-miner

HOST=$(head -1 /etc/caddy/Caddyfile | awk '{print $1}')
if ! grep -q "handle /miner/\*" /etc/caddy/Caddyfile; then
  cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak.$(date +%s)
  python3 - "$HOST" <<'PY'
import sys, re
host = sys.argv[1]; p = "/etc/caddy/Caddyfile"; s = open(p).read()
block = "  handle /miner/* {\n    reverse_proxy 127.0.0.1:8090\n  }\n"
s = s.replace(host + " {\n", host + " {\n" + block, 1)
open(p, "w").write(s)
PY
fi
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null
systemctl reload caddy || systemctl restart caddy
sleep 3
echo "HEALTH: $(curl -fsS -m 20 https://$HOST/miner/health)"
echo "AUDIT:  $(curl -fsS -m 20 -X POST https://$HOST/miner/contract-audit -H 'Content-Type: application/json' -d '{"contract":"Supplier agrees to deliver 500 units no later than 15 August 2026. Buyer will pay EUR 25,000 within 45 days of delivery. Status as of 1 October 2026: 500 units delivered on 20 August 2026; payment still outstanding."}' | head -c 400)"
B='{"batch":[{"tokens":[1,100,200,2]}],"foundation_hash":"p","adapter_hash":"p","tokenizer_hash":"p"}'
echo "V3 STILL UP: $(curl -fsS -m 60 -X POST https://$HOST/v3/runnable -H 'Content-Type: application/json' -d "$B" | head -c 120)"
echo MINER_SETUP_DONE

#!/usr/bin/env bash
# VM, as root: install Release Check at https://<host>/app (port 8095) with its own testnet agent wallet.
set -euo pipefail
REF="${1:-main}"; RAW="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF"
D=/opt/coa-app; mkdir -p $D /var/log/coa-app
for f in server.py index.html; do curl -fsSL "$RAW/app/$f" -o $D/$f; done
[ -d $D/venv ] || python3 -m venv $D/venv
$D/venv/bin/pip -q install eth-account==0.13.4 >/dev/null
if [ ! -f $D/agent.key ]; then
  umask 077; $D/venv/bin/python -c "from eth_account import Account; a=Account.create(); print(a.key.hex())" > $D/agent.key
fi
chmod 600 $D/agent.key
ADDR=$($D/venv/bin/python -c "from eth_account import Account; print(Account.from_key(open('$D/agent.key').read().strip()).address)")
cat > /etc/systemd/system/coa-app.service <<U
[Unit]
Description=Release Check app
After=network.target
[Service]
Environment=PORT=8095
ExecStart=$D/venv/bin/python $D/server.py
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload; systemctl enable coa-app >/dev/null 2>&1 || true; systemctl restart coa-app
HOST=$(head -1 /etc/caddy/Caddyfile | awk '{print $1}')
if ! grep -q "handle /app\*" /etc/caddy/Caddyfile; then
  python3 - "$HOST" <<'PY'
import sys; h=sys.argv[1]; p="/etc/caddy/Caddyfile"; s=open(p).read()
s=s.replace(h+" {\n", h+" {\n  handle /app* {\n    reverse_proxy 127.0.0.1:8095\n  }\n",1); open(p,"w").write(s)
PY
fi
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null && systemctl reload caddy
sleep 3
echo "APP: $(curl -fsS https://$HOST/app/api/health)"
echo "AGENT_ADDRESS=$ADDR"
echo "ESCROW: $(curl -fsS https://devnode.telegraphprotocol.com/v1/ledger/account/$(echo $ADDR | tr A-F a-f) | head -c 300)"
echo APP_SETUP_DONE

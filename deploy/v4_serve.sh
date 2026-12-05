#!/usr/bin/env bash
# VM, as root, after the v4 package was uploaded: validate it on the new foundation, serve it at
# /v4/runnable (port 8082), host the file at /files/v4/..., and close the upload receiver.
set -euo pipefail
KIT2=/opt/kit2; PKG=$KIT2/runs/COA_v4/CONTRACT_OBLIGATION_AUDIT.safetensors
FM_HASH=ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726
ENGINE_HASH=7927d9c857e575ac21b3f2a7b6d5b2fa0d1af8f2c8dd68ef75078ff56ef9a5e8
[ -s $PKG ] || { echo "no package uploaded yet"; exit 1; }
cd $KIT2
./adapterbuild lora --intent CONTRACT_OBLIGATION_AUDIT --package $PKG --foundation foundation/foundation.json \
  --score --engine foundation/foundation_engine.wasm --engine-hash $ENGINE_HASH | tail -c 600; echo
cat > /etc/systemd/system/adapterexec-v4.service <<U
[Unit]
Description=Telegraph adapterexec CONTRACT_OBLIGATION_AUDIT v4 (foundation ec9150)
After=network.target
[Service]
WorkingDirectory=$KIT2
Environment=FOUNDATION_MODEL_PATH=$KIT2/foundation/foundation.json
Environment=FOUNDATION_MODEL_HASH=$FM_HASH
Environment=FOUNDATION_MODEL_VERSION=minicheck-deberta-v3-large
Environment=FOUNDATION_ENGINE_WASM_PATH=$KIT2/foundation/foundation_engine.wasm
Environment=FOUNDATION_ENGINE_WASM_HASH=$ENGINE_HASH
ExecStart=$KIT2/adapterexec --package $PKG --listen 127.0.0.1:8082
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
U
mkdir -p /srv/coa-files/files/v4; cp $PKG /srv/coa-files/files/v4/CONTRACT_OBLIGATION_AUDIT.safetensors
systemctl daemon-reload; systemctl enable adapterexec-v4 >/dev/null 2>&1 || true; systemctl restart adapterexec-v4
systemctl stop coa-upload || true
HOST=$(head -1 /etc/caddy/Caddyfile | awk '{print $1}')
python3 - "$HOST" <<'PY'
import sys, re; h=sys.argv[1]; p="/etc/caddy/Caddyfile"; s=open(p).read()
s=re.sub(r"  handle /upload/\* \{.*?\n  \}\n", "", s, flags=re.S)
if "handle /v4/*" not in s:
    s=s.replace(h+" {\n", h+" {\n  handle /v4/* {\n    reverse_proxy 127.0.0.1:8082\n  }\n  handle /files/* {\n    root * /srv/coa-files\n    file_server\n  }\n",1)
open(p,"w").write(s)
PY
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null && systemctl reload caddy
sleep 25
B='{"batch":[{"tokens":[1,100,200,2]}],"foundation_hash":"p","adapter_hash":"p","tokenizer_hash":"p"}'
echo "V4: $(curl -fsS -m 90 -X POST https://$HOST/v4/runnable -H 'Content-Type: application/json' -d "$B")"
echo "FILE: $(curl -fsS https://$HOST/files/v4/CONTRACT_OBLIGATION_AUDIT.safetensors | sha256sum)"
echo "MINER: $(curl -fsS https://$HOST/miner/health)"
echo V4_SERVE_DONE

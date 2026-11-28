#!/usr/bin/env bash
# Run on the coa-eval VM as root. Serves the v3 adapter at /v3/runnable (port 8081)
# alongside v2 at /runnable (port 8080), validating v3 with the kit first.
set -euo pipefail
KIT=/opt/telegraph-wasm-baseline
V3_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/a690b7ad160e32f3fb6d69143eb1e848dcad405c/v3/CONTRACT_OBLIGATION_AUDIT.safetensors"
V3_SHA256="298e62ea3764f7c93d76b04029e3e1a6c65f54f54269b88bd1f7995910d6c8b9"
FM_HASH="675c4647469e021e184631ad5bf2b68ca518fcdc192100eee439a420a757300c"
ENGINE_HASH="7927d9c857e575ac21b3f2a7b6d5b2fa0d1af8f2c8dd68ef75078ff56ef9a5e8"
PKG=$KIT/runs/COA_v3/CONTRACT_OBLIGATION_AUDIT.safetensors

mkdir -p $KIT/runs/COA_v3
curl -fsSL -o $PKG "$V3_URL"
echo "$V3_SHA256  $PKG" | sha256sum -c -
cd $KIT
./adapterbuild lora --intent CONTRACT_OBLIGATION_AUDIT --package $PKG \
  --foundation foundation/foundation.json --score \
  --engine foundation/foundation_engine.wasm --engine-hash $ENGINE_HASH | tail -3

cat > /etc/systemd/system/adapterexec-v3.service <<EOF
[Unit]
Description=Telegraph adapterexec CONTRACT_OBLIGATION_AUDIT v3
After=network.target
[Service]
WorkingDirectory=$KIT
Environment=FOUNDATION_MODEL_PATH=$KIT/foundation/foundation.json
Environment=FOUNDATION_MODEL_HASH=$FM_HASH
Environment=FOUNDATION_MODEL_VERSION=minicheck-deberta-v3-large
Environment=FOUNDATION_ENGINE_WASM_PATH=$KIT/foundation/foundation_engine.wasm
Environment=FOUNDATION_ENGINE_WASM_HASH=$ENGINE_HASH
ExecStart=$KIT/adapterexec --package $PKG --listen 127.0.0.1:8081
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now adapterexec-v3

HOST=$(head -1 /etc/caddy/Caddyfile | awk '{print $1}')
cat > /etc/caddy/Caddyfile <<EOF
$HOST {
  handle /v3/* {
    reverse_proxy 127.0.0.1:8081
  }
  handle {
    reverse_proxy 127.0.0.1:8080
  }
}
EOF
systemctl reload caddy || systemctl restart caddy
sleep 20
B='{"batch":[{"tokens":[1,100,200,2]}],"foundation_hash":"p","adapter_hash":"p","tokenizer_hash":"p"}'
echo "V2: $(curl -fsS -m 60 -X POST https://$HOST/runnable -H 'Content-Type: application/json' -d "$B")"
echo "V3: $(curl -fsS -m 60 -X POST https://$HOST/v3/runnable -H 'Content-Type: application/json' -d "$B")"

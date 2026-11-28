#!/usr/bin/env bash
# Boot-time setup for the CONTRACT_OBLIGATION_AUDIT runnable endpoint on a fresh Ubuntu 24.04 VM.
# Builds the official telegraph-wasm-baseline kit, downloads the MiniCheck foundation,
# fetches the adapter (pinned commit), validates it, then serves it behind Caddy HTTPS.
set -euo pipefail
exec > >(tee -a /var/log/coa-setup.log) 2>&1
STATE=/opt/coa; mkdir -p $STATE
if [ -f $STATE/done ]; then echo "[coa] already set up"; exit 0; fi
echo "[coa] start $(date -u)"

ADAPTER_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/3d0e2508de7da7879576ee5f807efaafdaf3a5bb/CONTRACT_OBLIGATION_AUDIT.safetensors"
ADAPTER_SHA256="c45f86d06a60117667966cfd918019ab9d484a869b659c874d6fc1fd3d46f8eb"
FM_HASH="675c4647469e021e184631ad5bf2b68ca518fcdc192100eee439a420a757300c"
ENGINE_HASH="7927d9c857e575ac21b3f2a7b6d5b2fa0d1af8f2c8dd68ef75078ff56ef9a5e8"
KIT=/opt/telegraph-wasm-baseline

export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y build-essential git python3 python3-pip python3-venv curl ca-certificates caddy

if ! /usr/local/go/bin/go version 2>/dev/null | grep -q go1.25; then
  curl -fsSL -o /tmp/go.tgz https://go.dev/dl/go1.25.7.linux-amd64.tar.gz
  rm -rf /usr/local/go && tar -C /usr/local -xzf /tmp/go.tgz
fi
export PATH=$PATH:/usr/local/go/bin HOME=/root GOPATH=/root/go GOCACHE=/root/.cache/go-build
go version

[ -d $KIT ] || git clone https://github.com/telegraphprotocol/telegraph-wasm-baseline $KIT
cd $KIT
echo "[coa] kit commit $(git rev-parse HEAD)"
go build -o adapterbuild ./cmd/adapterbuild
go build -o adapterexec ./cmd/adapterexec
echo "[coa] tools built"
bash scripts/download-foundation.sh
echo "[coa] foundation downloaded"

mkdir -p runs/CONTRACT_OBLIGATION_AUDIT
PKG=$KIT/runs/CONTRACT_OBLIGATION_AUDIT/CONTRACT_OBLIGATION_AUDIT.safetensors
curl -fsSL -o $PKG "$ADAPTER_URL"
echo "$ADAPTER_SHA256  $PKG" | sha256sum -c -

echo "[coa] adapterbuild --score"
./adapterbuild lora --intent CONTRACT_OBLIGATION_AUDIT --package $PKG \
  --foundation foundation/foundation.json --score \
  --engine foundation/foundation_engine.wasm --engine-hash $ENGINE_HASH | tee $STATE/adapterbuild.json

cat > /etc/systemd/system/adapterexec.service <<EOF
[Unit]
Description=Telegraph adapterexec CONTRACT_OBLIGATION_AUDIT
After=network.target
[Service]
WorkingDirectory=$KIT
Environment=FOUNDATION_MODEL_PATH=$KIT/foundation/foundation.json
Environment=FOUNDATION_MODEL_HASH=$FM_HASH
Environment=FOUNDATION_MODEL_VERSION=minicheck-deberta-v3-large
Environment=FOUNDATION_ENGINE_WASM_PATH=$KIT/foundation/foundation_engine.wasm
Environment=FOUNDATION_ENGINE_WASM_HASH=$ENGINE_HASH
ExecStart=$KIT/adapterexec --package $PKG --listen 127.0.0.1:8080
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now adapterexec

IP=$(curl -fsS -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/network-interfaces/0/access-configs/0/external-ip)
HOST="$(echo $IP | tr . -).sslip.io"
printf '%s {\n  reverse_proxy 127.0.0.1:8080\n}\n' "$HOST" > /etc/caddy/Caddyfile
systemctl restart caddy
echo "https://$HOST/runnable" > $STATE/runnable_url
touch $STATE/done
echo "[coa] DONE runnable=https://$HOST/runnable $(date -u)"

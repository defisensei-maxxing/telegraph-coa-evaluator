#!/usr/bin/env bash
# Register the CONTRACT_OBLIGATION_AUDIT adapter on Telegraph testnet (Ethereum Sepolia).
# Run in Google Cloud Shell or any Linux/macOS terminal:
#   bash <(curl -fsSL https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/main/deploy/register.sh)
# Uses ~/coa-wallet.key if present (testnet wallet), otherwise asks for a key with a hidden prompt.
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
if ! command -v cast >/dev/null; then
  echo "Installing Foundry (cast)..."
  curl -fsSL https://foundry.paradigm.xyz | bash >/dev/null
  "$HOME/.foundry/bin/foundryup" >/dev/null
fi

DIAMOND=0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b
RPC=https://ethereum-sepolia-rpc.publicnode.com
USDC=0xcc194e1a843B658526D0D5C431f670028582Ae17
INTENT=CONTRACT_OBLIGATION_AUDIT
WASM_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/a690b7ad160e32f3fb6d69143eb1e848dcad405c/v3/CONTRACT_OBLIGATION_AUDIT.safetensors"
RUNNABLE_URL="${RUNNABLE_URL:-https://34-39-1-153.sslip.io/v3/runnable}"
EXPECTED_HASH=0xca0ab5817e54ba5930becce6b63b30d8a844878eb2e3d0608f385ffe6fbbba74
BOND=5000000

echo "1/6 Hashing the served adapter file..."
TMP=$(mktemp); curl -fsSL "$WASM_URL" -o "$TMP"
WASM_HASH=$(cast keccak < "$TMP"); rm -f "$TMP"
[ "$WASM_HASH" = "$EXPECTED_HASH" ] || { echo "STOP: served file hash $WASM_HASH does not match $EXPECTED_HASH"; exit 1; }
echo "    OK $WASM_HASH"

echo "2/6 Checking the runnable endpoint..."
REPLY=$(curl -fsS -m 60 -X POST "$RUNNABLE_URL" -H 'Content-Type: application/json' \
  -d '{"batch":[{"tokens":[1,100,200,2]}],"foundation_hash":"probe","adapter_hash":"probe","tokenizer_hash":"probe"}')
echo "$REPLY" | grep -q "${EXPECTED_HASH#0x}" || { echo "STOP: endpoint did not report the expected adapter hash: $REPLY"; exit 1; }
echo "    OK endpoint live and serving this adapter"

KEY_FILE="${KEY_FILE:-$HOME/coa-wallet.key}"
if [ -f "$KEY_FILE" ]; then
  KEY=$(tr -d '[:space:]' < "$KEY_FILE"); echo "3/6 Using the testnet wallet key in $KEY_FILE"
else
  read -rsp "3/6 Paste your TESTNET wallet private key (hidden, not saved): " KEY; echo
fi
ADDR=$(cast wallet address --private-key "$KEY")
FEE_ADDRESS="${FEE_ADDRESS:-$ADDR}"
echo "    Wallet:      $ADDR"
echo "    Fee address: $FEE_ADDRESS"

echo "4/6 Checking Sepolia balances (waiting for gas if needed)..."
for i in $(seq 1 30); do
  WEI=$(cast balance "$ADDR" --rpc-url "$RPC")
  [ "$WEI" != "0" ] && break
  echo "    no Sepolia ETH yet, waiting 10s ($i/30)"; sleep 10
done
[ "$WEI" != "0" ] || { echo "STOP: wallet $ADDR has no Sepolia ETH for gas."; exit 1; }
ETH=$(cast balance "$ADDR" --rpc-url "$RPC" --ether)
USDC_BAL=$(cast call "$USDC" "balanceOf(address)(uint256)" "$ADDR" --rpc-url "$RPC" | awk '{print $1}')
echo "    Sepolia ETH: $ETH   Test USDC (6 dp): $USDC_BAL"
if [ "$USDC_BAL" -lt "$BOND" ]; then
  echo "    Minting 10 test USDC (anyone can mint this test token)..."
  cast send "$USDC" "mint(address,uint256)" "$ADDR" 10000000 --rpc-url "$RPC" --private-key "$KEY" >/dev/null
  for i in $(seq 1 12); do
    USDC_BAL=$(cast call "$USDC" "balanceOf(address)(uint256)" "$ADDR" --rpc-url "$RPC" | awk '{print $1}')
    [ "$USDC_BAL" -ge "$BOND" ] && break; sleep 5
  done
  echo "    Test USDC now: $USDC_BAL"
  [ "$USDC_BAL" -ge "$BOND" ] || { echo "STOP: mint did not give enough test USDC."; exit 1; }
fi
ALLOW=$(cast call "$USDC" "allowance(address,address)(uint256)" "$ADDR" "$DIAMOND" --rpc-url "$RPC" | awk '{print $1}')
if [ "$ALLOW" -lt "$BOND" ]; then
  echo "    Approving the registration bond (allowance up to 5 test USDC)."
  cast send "$USDC" "approve(address,uint256)" "$DIAMOND" "$BOND" --rpc-url "$RPC" --private-key "$KEY" >/dev/null
  for i in $(seq 1 12); do
    ALLOW=$(cast call "$USDC" "allowance(address,address)(uint256)" "$ADDR" "$DIAMOND" --rpc-url "$RPC" | awk '{print $1}')
    [ "$ALLOW" -ge "$BOND" ] && break; sleep 5
  done
  echo "    Approved (allowance $ALLOW)"
else
  echo "    Bond already approved"
fi

echo "5/6 Dry run (free)..."
ID=$(cast call "$DIAMOND" "registerWasm(bytes32,string,string,address,string)(uint256)" \
  "$WASM_HASH" "$WASM_URL" "$INTENT" "$FEE_ADDRESS" "$RUNNABLE_URL" --from "$ADDR" --rpc-url "$RPC")
echo "    Dry run OK. Expected registrationId: $ID"

read -rp "6/6 Type REGISTER to send the real registration: " OK
[ "$OK" = "REGISTER" ] || { echo "Cancelled. Nothing was registered."; exit 0; }
cast send "$DIAMOND" "registerWasm(bytes32,string,string,address,string)(uint256)" \
  "$WASM_HASH" "$WASM_URL" "$INTENT" "$FEE_ADDRESS" "$RUNNABLE_URL" --rpc-url "$RPC" --private-key "$KEY" \
  | grep -E "^(status|transactionHash|blockNumber)"
unset KEY
echo "Registered. registrationId (from dry run): $ID"
echo "Save the transactionHash and registrationId. Allow up to ~3.5 hours to become active."

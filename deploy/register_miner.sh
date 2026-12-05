#!/usr/bin/env bash
# Register the COA miner (CONTRACT_OBLIGATION_AUDIT_GENERAL) on Telegraph testnet (Ethereum Sepolia).
# Run in Google Cloud Shell. Uses ~/coa-wallet.key (testnet wallet), else a hidden prompt.
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
command -v cast >/dev/null || { curl -fsSL https://foundry.paradigm.xyz | bash >/dev/null; "$HOME/.foundry/bin/foundryup" >/dev/null; }
DIAMOND=0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b
RPC=https://ethereum-sepolia-rpc.publicnode.com
USDC=0xcc194e1a843B658526D0D5C431f670028582Ae17
INTENTS='["CONTRACT_OBLIGATION_AUDIT_GENERAL"]'
YAML_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/c4834d911342e9917c960dfea21a4794de76628a/miner/miner.yaml"
MIN_PRICE=10000
NODE=https://devnode.telegraphprotocol.com

echo "1/6 Hashing the hosted YAML (exact bytes)..."
TMP=$(mktemp); curl -fsSL "$YAML_URL" -o "$TMP"
YAML_HASH="0x$(sha256sum "$TMP" | awk '{print $1}')"; rm -f "$TMP"; echo "    $YAML_HASH"

echo "2/6 Checking the miner endpoint and intent..."
curl -fsS -m 20 https://34-39-1-153.sslip.io/miner/health; echo
echo "    canonical: $(cast call $DIAMOND 'isCanonicalIntent(string)(bool)' CONTRACT_OBLIGATION_AUDIT_GENERAL --rpc-url $RPC)"
echo "    slug check: $(curl -s $NODE/engine/validator/v1/miners/sensei-contract-audit | head -c 120)"

KEY_FILE="${KEY_FILE:-$HOME/coa-wallet.key}"
if [ -f "$KEY_FILE" ]; then KEY=$(tr -d '[:space:]' < "$KEY_FILE"); echo "3/6 Using testnet key in $KEY_FILE"
else read -rsp "3/6 Paste your TESTNET wallet private key (hidden, not saved): " KEY; echo; fi
ADDR=$(cast wallet address --private-key "$KEY"); echo "    Wallet: $ADDR"

echo "4/6 Bond..."
Q=$(cast call $DIAMOND "quoteMinerBond(uint256)(uint256,uint256)" 1 --rpc-url $RPC || true); echo "    quote: $(echo $Q | tr '\n' ' ')"
NEED=$(echo "$Q" | sed -n 2p | awk '{print $1}'); NEED=${NEED:-1000000}
HAVE=$(cast call $DIAMOND "minerBondOf(address)(uint256,uint256,uint256)" "$ADDR" --rpc-url $RPC 2>/dev/null | sed -n 2p | awk '{print $1}' || true)
echo "    bond for 1 intent: $NEED (6dp); already covered: ${HAVE:-0}"
BAL=$(cast call $USDC "balanceOf(address)(uint256)" "$ADDR" --rpc-url $RPC | awk '{print $1}')
echo "    test USDC: $BAL   Sepolia ETH: $(cast balance $ADDR --rpc-url $RPC --ether)"
if [ "$BAL" -lt "$NEED" ]; then cast send $USDC "mint(address,uint256)" "$ADDR" 10000000 --rpc-url $RPC --private-key "$KEY" >/dev/null; sleep 15; fi
ALLOW=$(cast call $USDC "allowance(address,address)(uint256)" "$ADDR" $DIAMOND --rpc-url $RPC | awk '{print $1}')
if [ "$ALLOW" -lt "$NEED" ]; then cast send $USDC "approve(address,uint256)" $DIAMOND 2000000 --rpc-url $RPC --private-key "$KEY" >/dev/null; echo "    approved 2 test USDC"; sleep 20; fi

echo "5/6 Dry run (free)..."
ID=$(cast call $DIAMOND "registerMiner(string,bytes32,address,uint256,string[])(uint256)" "$YAML_URL" "$YAML_HASH" "$ADDR" $MIN_PRICE "$INTENTS" --from "$ADDR" --rpc-url $RPC)
echo "    Dry run OK. Expected miner registrationId: $ID"

read -rp "6/6 Type REGISTER to send the real registration: " OK
[ "$OK" = "REGISTER" ] || { echo "Cancelled. Nothing was registered."; exit 0; }
cast send $DIAMOND "registerMiner(string,bytes32,address,uint256,string[])" "$YAML_URL" "$YAML_HASH" "$ADDR" $MIN_PRICE "$INTENTS" --rpc-url $RPC --private-key "$KEY" | grep -E "^(status|transactionHash|blockNumber)"
unset KEY
echo "Registered miner. registrationId: $ID"
echo "Check activation in ~15 min: curl -s $NODE/api/miners/$ID"

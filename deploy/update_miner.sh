#!/usr/bin/env bash
# Cloud Shell: re-submit miner 6351 (same YAML) after a code fix, so the node validates it again.
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
DIAMOND=0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b; RPC=https://ethereum-sepolia-rpc.publicnode.com
ID=6351; INTENTS='["CONTRACT_OBLIGATION_AUDIT_GENERAL"]'; MIN_PRICE=10000
YAML_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/c4834d911342e9917c960dfea21a4794de76628a/miner/miner.yaml"
YAML_HASH="0x$(curl -fsSL "$YAML_URL" | sha256sum | awk '{print $1}')"
KEY=$(tr -d '[:space:]' < "$HOME/coa-wallet.key"); ADDR=$(cast wallet address --private-key "$KEY")
echo "Miner health: $(curl -fsS https://34-39-1-153.sslip.io/miner/health)"
cast call $DIAMOND "updateMiner(uint256,string,bytes32,address,uint256,string[])(uint256)" $ID "$YAML_URL" "$YAML_HASH" "$ADDR" $MIN_PRICE "$INTENTS" --from "$ADDR" --rpc-url $RPC >/dev/null && echo "Dry run OK (miner $ID, same YAML $YAML_HASH)"
read -rp "Type UPDATE to re-submit miner $ID: " OK; [ "$OK" = "UPDATE" ] || { echo cancelled; exit 0; }
cast send $DIAMOND "updateMiner(uint256,string,bytes32,address,uint256,string[])" $ID "$YAML_URL" "$YAML_HASH" "$ADDR" $MIN_PRICE "$INTENTS" --rpc-url $RPC --private-key "$KEY" | grep -E "^(status|transactionHash)"
unset KEY; echo "Re-validation in ~15 min: https://devnode.telegraphprotocol.com/api/miners/$ID/validation"

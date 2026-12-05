#!/usr/bin/env bash
# Cloud Shell: fund the Release Check agent's Telegraph escrow from the testnet wallet (~/coa-wallet.key).
#   bash fund_app.sh <AGENT_ADDRESS> [amount_uusdc, default 3000000 = 3 test USDC]
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
DIAMOND=0x72a70e949362670Bf8bceAd24eFC5b8f950aa08b; RPC=https://ethereum-sepolia-rpc.publicnode.com; USDC=0xcc194e1a843B658526D0D5C431f670028582Ae17
AGENT="$1"; AMT="${2:-3000000}"
KEY=$(tr -d '[:space:]' < "$HOME/coa-wallet.key"); ME=$(cast wallet address --private-key "$KEY")
echo "From $ME -> escrow of $AGENT : $AMT uUSDC (test USDC on Sepolia)"
echo "Wallet test USDC: $(cast call $USDC 'balanceOf(address)(uint256)' $ME --rpc-url $RPC)"
read -rp "Type FUND to deposit: " OK; [ "$OK" = "FUND" ] || { echo cancelled; exit 0; }
cast send $USDC "approve(address,uint256)" $DIAMOND $AMT --rpc-url $RPC --private-key "$KEY" >/dev/null; sleep 15
cast send $DIAMOND "depositUSDCFor(address,uint256)" "$AGENT" $AMT --rpc-url $RPC --private-key "$KEY" | grep -E "^(status|transactionHash)"
unset KEY; sleep 5
echo "Agent escrow: $(curl -s https://devnode.telegraphprotocol.com/v1/ledger/account/$(echo $AGENT | tr A-F a-f))"

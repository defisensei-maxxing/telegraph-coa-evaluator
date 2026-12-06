#!/usr/bin/env bash
# Upload evaluation material (preference pairs) to the Telegraph eval pool, signed with the
# testnet wallet in ~/coa-wallet.key (EIP-191 personal_sign, as the eval-pool docs require).
# Usage: bash evalpool_submit.sh <git-ref> [file-in-repo] [intent]
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
REF="${1:?git ref}"; FILE="${2:-data/evalpool/coa_hard_v1.jsonl}"; INTENT="${3:-CONTRACT_OBLIGATION_AUDIT}"
NODE=https://devnode.telegraphprotocol.com; CHAIN=11155111
TMP=$(mktemp -d); BODY="$TMP/body.jsonl"
curl -fsSL "https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF/$FILE" -o "$BODY"
ROWS=$(wc -l < "$BODY"); SHA=$(sha256sum "$BODY" | cut -d' ' -f1)
KEY=$(tr -d '[:space:]' < "$HOME/coa-wallet.key"); ADDR=$(cast wallet address --private-key "$KEY")
NONCE="coa-$(date +%s)-$RANDOM$RANDOM"
MSG=$(printf 'Telegraph eval-pool submission v1\nintent_id: %s\nbody_sha256: %s\nnonce: %s\nchain_id: %s' "$INTENT" "$SHA" "$NONCE" "$CHAIN")
SIG=$(cast wallet sign --private-key "$KEY" "$MSG"); unset KEY
echo "Uploading $ROWS rows to $INTENT from $ADDR (body sha256 $SHA)"
curl -sS -X POST "$NODE/api/evalpool/submissions?intent_id=$INTENT&submitter=$ADDR" \
  -H 'Content-Type: application/x-ndjson' -H "X-Evalpool-Signature: $SIG" -H "X-Evalpool-Nonce: $NONCE" \
  --data-binary @"$BODY"; echo
sleep 5
echo "Mine:"; curl -sS "$NODE/api/evalpool/submissions/mine?submitter=$ADDR&intent_id=$INTENT" | head -c 1500; echo
rm -rf "$TMP"

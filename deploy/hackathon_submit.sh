#!/usr/bin/env bash
# Season II signed Submission API (https://anjoman.ai/docs/using/hackathon-submission-api).
# Signs with the wallet that registered the item (~/coa-wallet.key, testnet) and files the entry
# under the Anjoman account wallet given as ACCOUNT. Shows everything, then asks you to type SUBMIT.
# Usage:
#   bash hackathon_submit.sh MINER 6351 <ACCOUNT> <ref>      (body: docs/entries/miner_6351.json)
#   bash hackathon_submit.sh WASM  806  <ACCOUNT> <ref>      (body: docs/entries/wasm_806.json)
#   bash hackathon_submit.sh EVAL  all  <ACCOUNT> <ref>      (one entry per admitted row hash, body: docs/entries/eval_rows.json)
#   bash hackathon_submit.sh LIST  -    <ACCOUNT> <ref>
set -euo pipefail
export PATH="$HOME/.foundry/bin:$PATH"
TRACK=$1; ITEM=$2; ACCOUNT=$(echo "$3" | tr 'A-F' 'a-f'); REF=${4:-main}
API=https://backend.telegraphprotocol.com; NODE=https://devnode.telegraphprotocol.com
RAW=https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF
KEY=$(tr -d '[:space:]' < "$HOME/coa-wallet.key"); ADDR=$(cast wallet address --private-key "$KEY")
msg(){ printf 'Telegraph Hackathon S2\nAction: %s\nTrack: %s\nItem: %s\nAccount: %s\nIssued: %s' "$1" "$2" "$3" "$ACCOUNT" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"; }
body(){ # $1 entry json, $2 message, $3 signature
  python3 - "$1" "$2" "$3" <<'PY'
import json,sys; d=json.load(open(sys.argv[1])); d["message"]=sys.argv[2]; d["signature"]=sys.argv[3]; print(json.dumps(d))
PY
}
echo "Signer (registering wallet): $ADDR"; echo "Anjoman account: $ACCOUNT"
if [ "$TRACK" = LIST ]; then
  M=$(printf 'Telegraph Hackathon S2\nAction: list\nIssued: %s' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"); S=$(cast wallet sign --private-key "$KEY" "$M")
  curl -sS -X POST $API/hackathon/signed/submissions/list -H 'Content-Type: application/json' -d "$(python3 -c 'import json,sys;print(json.dumps({"message":sys.argv[1],"signature":sys.argv[2]}))' "$M" "$S")"; echo; exit 0
fi
case $TRACK in MINER) F=miner_6351.json;; WASM) F=wasm_806.json;; EVAL) F=eval_rows.json;; *) echo "bad track"; exit 1;; esac
TMP=$(mktemp); curl -fsSL "$RAW/docs/entries/$F" -o "$TMP"
echo "--- entry fields ($F) ---"; python3 -m json.tool "$TMP"
if [ "$TRACK" = EVAL ]; then
  HASHES=$(curl -fsSL "$NODE/api/evalpool/submissions/mine?submitter=$ADDR&intent_id=CONTRACT_OBLIGATION_AUDIT" | python3 -c 'import json,sys;print("\n".join(("" if __import__("os").environ.get("NOX") else "0x")+r["row_hash"] for r in json.load(sys.stdin)["rows"] if r["status"] in ("admitted","eligible")))')
  echo "--- $(echo "$HASHES" | wc -l) row hashes to submit (one entry each) ---"; echo "$HASHES" | head -3; echo "..."
  [ -n "${ONLY1:-}" ] && HASHES=$(echo "$HASHES" | head -1)
  [ -n "${SKIP:-}" ] && HASHES=$(echo "$HASHES" | tail -n +$((SKIP+1)))
  EP=$API/hackathon/signed/eval-submissions
else HASHES=$ITEM; EP=$API/hackathon/signed/submissions; fi
ACT=submit; METHOD=POST; if [ -n "${EDIT_ID:-}" ]; then ACT=edit; METHOD=PATCH; EP=$API/hackathon/signed/submissions/$EDIT_ID; fi
echo "--- example signed message ---"; msg $ACT "$TRACK" "$(echo "$HASHES" | head -1)"; echo
read -rp "Type SUBMIT to send: " OK; [ "$OK" = SUBMIT ] || { echo "Cancelled. Nothing sent."; exit 0; }
n=0; for H in $HASHES; do
  M=$(msg $ACT "$TRACK" "$H"); S=$(cast wallet sign --private-key "$KEY" "$M")
  R=$(curl -sS -w ' HTTP%{http_code}' -X $METHOD "$EP" -H 'Content-Type: application/json' -d "$(body "$TMP" "$M" "$S")")
  n=$((n+1)); echo "[$n] $H -> ${R:0:300}"; sleep 1
  if [ $n = 1 ] && ! echo "$R" | grep -q 'HTTP2'; then echo "First entry failed; stopping so nothing else is sent."; break; fi
done
unset KEY; rm -f "$TMP"

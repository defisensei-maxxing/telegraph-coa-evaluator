#!/usr/bin/env bash
# Run the sample Release Check cases against the live app (each buys 2 paid audits on Telegraph).
set -euo pipefail
REF="${1:-main}"; HOST=https://34-39-1-153.sslip.io
curl -fsSL "https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF/app/sample_checks.jsonl" | while read -r line; do
  name=$(echo "$line" | python3 -c 'import sys,json;print(json.load(sys.stdin)["name"])')
  body=$(echo "$line" | python3 -c 'import sys,json;print(json.dumps({"contract":json.load(sys.stdin)["contract"]}))')
  curl -sS -m 240 -X POST "$HOST/app/api/check" -H 'Content-Type: application/json' -d "$body" | python3 -c '
import sys,json; r=json.load(sys.stdin); n=sys.argv[1]
au=" | ".join(f"{a.get(\"miner_id\")}:{a.get(\"verdict\")}:{(a.get(\"receipt\") or {}).get(\"epoch\",\"-\")}:{\"ok\" if a.get(\"receipt\") else (a.get(\"error\") or \"\")[:40]}" for a in r.get("audits",[]))
print(f"{n:28s} {r.get(\"decision\")}  spent={r.get(\"spent_uusdc\")}  {r.get(\"seconds\")}s  [{au}]")' "$name"
done

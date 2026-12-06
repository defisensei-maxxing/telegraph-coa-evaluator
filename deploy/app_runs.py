"""Run the sample Release Check cases against the live app (each buys 2 paid audits on Telegraph).
Usage: python3 app_runs.py [git-ref]"""
import json, sys, urllib.request
REF = sys.argv[1] if len(sys.argv) > 1 else "main"; HOST = "https://34-39-1-153.sslip.io"
src = f"https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/{REF}/app/sample_checks.jsonl"
for line in urllib.request.urlopen(src).read().decode().splitlines():
    case = json.loads(line)
    req = urllib.request.Request(f"{HOST}/app/api/check", data=json.dumps({"contract": case["contract"]}).encode(),
                                 headers={"Content-Type": "application/json"})
    try: r = json.loads(urllib.request.urlopen(req, timeout=300).read())
    except Exception as e: print(f"{case['name']:28s} ERROR {e}"); continue
    au = " | ".join(f"{a.get('miner_id')}:{a.get('verdict')}:" + (f"epoch {a['receipt'].get('epoch_id')}" if a.get('receipt') else f"no receipt ({(a.get('error') or '')[:40]})")
                    for a in r.get("audits", []))
    print(f"{case['name']:28s} {r.get('decision'):8s} spent={r.get('spent_uusdc')} {r.get('seconds')}s  [{au}]", flush=True)

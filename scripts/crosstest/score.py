#!/usr/bin/env python3
"""Score (prompt, answer) pairs with the live COA evaluator (registrationId 308).

Text is formatted and tokenized the way the kit does it (float_runtime/train_adapter.py):
"### Task:\n<prompt>\n\n### Answer:\n<answer>", the foundation's tokenizer.json, truncation at 512.
The endpoint returns each score as the bits of a float32; higher means the evaluator prefers the answer.

Usage: score.py PAIRS.jsonl OUT.json [ENDPOINT]
"""
import json, struct, sys, urllib.request
from tokenizers import Tokenizer

TOK = "/opt/telegraph-wasm-baseline/foundation/tokenizer.json"
MAX_LEN = 512


def fmt(prompt, answer):
    return f"### Task:\n{prompt}\n\n### Answer:\n{answer}"


def score(endpoint, tok, texts):
    batch = [{"tokens": tok.encode(t).ids} for t in texts]
    body = json.dumps({"batch": batch, "foundation_hash": "p", "adapter_hash": "p", "tokenizer_hash": "p"}).encode()
    req = urllib.request.Request(endpoint, body, {"Content-Type": "application/json"})
    resp = json.load(urllib.request.urlopen(req, timeout=600))
    vals = [struct.unpack("<f", struct.pack("<I", r["score"]))[0] for r in resp["results"]]
    return vals, resp.get("adapter_hash")


def main():
    pairs_path, out_path = sys.argv[1], sys.argv[2]
    endpoint = sys.argv[3] if len(sys.argv) > 3 else "https://34-39-1-153.sslip.io/v3/runnable"
    tok = Tokenizer.from_file(TOK)
    tok.enable_truncation(MAX_LEN)
    pairs = [json.loads(l) for l in open(pairs_path) if l.strip()]
    rows, correct = [], 0
    for i, p in enumerate(pairs):
        texts = [fmt(p["prompt"], p["chosen"]), fmt(p["prompt"], p["rejected"])]
        (sc, sr), ahash = score(endpoint, tok, texts)
        ok = sc > sr
        correct += ok
        rows.append({"id": p.get("id", i), "error_type": p.get("error_type"), "score_chosen": sc,
                     "score_rejected": sr, "margin": sc - sr, "correct": ok,
                     "tokens_chosen": len(tok.encode(texts[0]).ids), "tokens_rejected": len(tok.encode(texts[1]).ids)})
        print(f"{rows[-1]['id']}: chosen {sc:+.4f} rejected {sr:+.4f} -> {'OK' if ok else 'WRONG'}", flush=True)
    res = {"pairs": len(pairs), "correct": correct, "accuracy": correct / len(pairs), "adapter_hash": ahash,
           "endpoint": endpoint, "rows": rows}
    json.dump(res, open(out_path, "w"), indent=1)
    print(f"RESULT {correct}/{len(pairs)} = {correct/len(pairs):.3f}  adapter_hash={ahash}")


if __name__ == "__main__":
    main()

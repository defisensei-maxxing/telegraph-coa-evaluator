"""Score a trained adapter on held-out sets with the kit's own evaluate().
Run from inside telegraph-wasm-baseline:  python /content/coa/scripts/colab_eval.py runs/COA_v4/adapter
"""
import sys, json
from float_runtime.train_adapter import (Hyperparams, read_pairs_jsonl, evaluate, DEFAULT_BASE, BASE_REVISION)
import torch
from peft import PeftModel
from transformers import AutoModelForSequenceClassification, AutoTokenizer

adapter = sys.argv[1]
tok = AutoTokenizer.from_pretrained(DEFAULT_BASE, revision=BASE_REVISION)
base = AutoModelForSequenceClassification.from_pretrained(DEFAULT_BASE, revision=BASE_REVISION, num_labels=2,
                                                          torch_dtype=torch.float32, attn_implementation="eager")
base.config.pad_token_id = tok.pad_token_id
model = PeftModel.from_pretrained(base, adapter).to("cuda" if torch.cuda.is_available() else "cpu")
hp = Hyperparams()
out = {}
for name in ["val_v2", "crosstest"]:
    path = {"val_v2": "/content/coa/data/val_v2.jsonl", "crosstest": "/content/coa/data/crosstest/pairs.jsonl"}[name]
    rep = evaluate(model, tok, read_pairs_jsonl(path), hp)
    out[name] = {k: rep[k] for k in ("n_eval", "pairwise_accuracy", "length_baseline")}
print("HELDOUT", json.dumps(out))

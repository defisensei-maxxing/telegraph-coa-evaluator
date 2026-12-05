"""Score a trained adapter on held-out sets with the kit's own evaluate() (kit with references, 2026-12-05).
Run from inside telegraph-wasm-baseline:  PYTHONPATH=. python /content/coa/scripts/colab_eval.py runs/COA_v4/adapter
"""
import sys, json
import float_runtime.train_adapter as T
import torch
from peft import PeftModel
from transformers import AutoModelForSequenceClassification

adapter = sys.argv[1]
base = T.TRAINING_BASE_DIR
tok = T.load_foundation_tokenizer(base)
m = AutoModelForSequenceClassification.from_pretrained(base, num_labels=2, torch_dtype=torch.float32, attn_implementation="eager")
m.config.pad_token_id = tok.pad_token_id
model = PeftModel.from_pretrained(m, adapter).to("cuda" if torch.cuda.is_available() else "cpu")
hp = T.Hyperparams()
out = {}
for name, path in [("val_v2 (no reference)", "/content/coa/data/val_v2.jsonl"),
                   ("val_v2 (with reference)", "/content/coa/data/val_v2_ref.jsonl"),
                   ("praman_crosstest (no reference)", "/content/coa/data/crosstest/pairs.jsonl")]:
    rep = T.evaluate(model, tok, T.read_pairs_jsonl(path, allow_no_reference=True), hp)
    out[name] = {k: rep[k] for k in ("n_eval", "pairwise_accuracy", "length_baseline")}
print("HELDOUT", json.dumps(out))

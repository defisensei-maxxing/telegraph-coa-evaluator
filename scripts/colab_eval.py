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
base_m = AutoModelForSequenceClassification.from_pretrained(base, num_labels=2, torch_dtype=torch.float32, attn_implementation="eager").to(model.device)
base_m.config.pad_token_id = tok.pad_token_id
out = {}
for name, path in [("val_v2 (no reference)", "/content/coa/data/val_v2.jsonl"),
                   ("val_v2 (with reference)", "/content/coa/data/val_v2_ref.jsonl"),
                   ("praman_crosstest (no reference)", "/content/coa/data/crosstest/pairs.jsonl")]:
    pairs = T.read_pairs_jsonl(path, allow_no_reference=True)
    rep = T.evaluate(model, tok, pairs, hp); b = T.evaluate(base_m, tok, pairs, hp)
    out[name] = {"n": rep["n_eval"], "v4": rep["pairwise_accuracy"], "foundation_alone": b["pairwise_accuracy"]}
print("HELDOUT", json.dumps(out))

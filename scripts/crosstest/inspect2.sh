#!/usr/bin/env bash
# Shows how the kit turns (prompt, answer) into token IDs (read-only).
KIT=/opt/telegraph-wasm-baseline
cd $KIT || exit 1
echo "== foundation files"; ls foundation
echo "== train_adapter tokenization"
grep -nE "tok\(|tokenizer\(|encode|text_pair|truncation|max_length|def _reward|def evaluate|chosen|prompt" float_runtime/train_adapter.py | head -40
echo "== gen_tokenizer_vectors"
sed -n 1,60p tools/minicheck/gen_tokenizer_vectors.py

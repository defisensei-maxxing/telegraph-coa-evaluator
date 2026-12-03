#!/usr/bin/env bash
# Runs on the VM: installs the tokenizer library in a venv, then scores
# (1) the 50 unseen-family pairs as a pipeline check and (2) the Praman Desk cross-test pairs.
set -e
REF=${1:-main}
RAW=https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/$REF
W=/opt/crosstest; mkdir -p $W; cd $W
[ -x venv/bin/python ] || python3 -m venv venv
venv/bin/pip -q install tokenizers==0.20.3 2>&1 | tail -1
for f in scripts/crosstest/score.py data/val_v2.jsonl data/crosstest/pairs.jsonl; do curl -sfL $RAW/$f -o $(basename $f); done
echo "== pipeline check: val_v2 (expect 38/50 from the kit run)"
venv/bin/python score.py val_v2.jsonl val_v2_result.json | tail -3
echo "== Praman Desk cross-test"
venv/bin/python score.py pairs.jsonl crosstest_result.json
echo "== JSON"; cat crosstest_result.json; echo; python3 -c "import json;d=json.load(open('val_v2_result.json'));print('VAL',d['correct'],d['pairs'])"

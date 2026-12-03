#!/usr/bin/env bash
# Prints what the VM has for turning text into token IDs (read-only).
KIT=/opt/telegraph-wasm-baseline
cd $KIT || exit 1
echo "== cmd"; ls cmd
echo "== tools"; ls tools tools/minicheck 2>/dev/null
echo "== foundation"; ls foundation 2>/dev/null | head -30
echo "== tokenizer refs"; grep -rIl -iE "tokeniz" --include=*.go --include=*.py . 2>/dev/null | grep -v _test | head -30
echo "== python"; python3 --version; ls -d $KIT/.venv venv /opt/*venv* 2>/dev/null
python3 -c "import transformers,torch;print('transformers',transformers.__version__,'torch',torch.__version__)" 2>&1 | tail -1
for v in $KIT/.venv $KIT/venv; do [ -x $v/bin/python ] && $v/bin/python -c "import transformers,torch;print('venv ok',transformers.__version__)" 2>&1 | tail -1; done
echo "== score flags"; ./adapterbuild lora --help 2>&1 | head -40
echo "== disk"; df -h / | tail -1; free -g | head -2

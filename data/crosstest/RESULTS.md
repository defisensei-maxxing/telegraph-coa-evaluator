# Cross-test: Praman Desk miner #6314 scored by evaluator 308

**Date:** 3 Dec 2026. **Network:** Telegraph testnet. **Evaluator:** registrationId 308, adapter hash `ca0ab581…fbbba74`, live endpoint `/v3/runnable`.

## What was tested

Praman Desk (another Season II team) sent 8 live `CONTRACT_OBLIGATION_AUDIT_GENERAL` prompt and answer pairs from their Miner #6314 (`/api/miner/contract-obligation`). The original file is `praman_desk_8_cases.json`, copied from [VishAlgoDev/praman-desk](https://github.com/VishAlgoDev/praman-desk) at commit `1c718d9`.

A single score from an evaluator says little on its own, so each miner answer was paired with a copy carrying **one decisive error** of the kinds the adapter was trained on: a miscounted deadline, a wrong clock start, a wrong party, a dropped condition or an invented term (`pairs.jsonl`). The question: does evaluator 308 score the miner's real answer above the one-error copy?

Text was formatted and tokenized exactly as the kit does (`### Task:` / `### Answer:`, the foundation's `tokenizer.json`, 512-token limit). **Pipeline check:** the same script re-scored the 50 unseen-family test pairs (`data/val_v2.jsonl`) and got **38/50**, the same as the kit's own run, so the pipeline matches the kit.

## Result: 3 of 8

| Case | Error in the copy | Real answer | One-error copy | Margin | Picked the real answer? |
|---|---|---|---|---|---|
| C1 | miscounted deadline (154 → 184 days) | −3.175 | −3.161 | −0.014 | No |
| C2 | wrong clock start (due 4 Oct → 29 Sep) | −3.766 | −3.907 | +0.140 | Yes |
| C3 | wrong party (Client → Consultant pays) | −3.771 | −3.733 | −0.039 | No |
| C4 | dropped condition (5% cap ignored) | −3.974 | −3.912 | −0.062 | No |
| C5 | invented term (carry-forward allowed) | −3.773 | −3.719 | −0.054 | No |
| C6 | invented term (facts not in the clause) | −3.364 | −4.352 | +0.989 | Yes |
| C7 | wrong party (supplier pays interest) | −4.188 | −4.167 | −0.021 | No |
| C8 | miscounted deadline (43.2 → 432 min) | −4.239 | −4.278 | +0.038 | Yes |

## What this shows

- On Praman Desk's real output format, the adapter does **not** reliably catch a single-token change (one number, one party name). In 7 of 8 cases the two scores are within 0.15 of each other, so it is close to indifferent.
- It clearly caught the one large error: C6, where the copy invents performance facts the clause never states (margin +0.99).
- This is weaker than the in-distribution results (83.7% held-out, 76% unseen families). Likely reasons: the miner's answers use a different structure (obligation codes like `OB-1 … -> MET`, status data inside the prompt) from the training pairs, and 8 pairs is a very small sample.
- **Next step:** add miner-style answers with single-token errors to the training data, so the adapter learns to read real Provider output.

Rescore: `python3 scripts/crosstest/score.py data/crosstest/pairs.jsonl out.json` on a machine with the kit's `tokenizer.json` (see `scripts/crosstest/run.sh`). Raw scores: `results.json`.

Thanks to Praman Desk for sharing live outputs.

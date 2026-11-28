# Telegraph Evaluator Adapter: CONTRACT_OBLIGATION_AUDIT

**Event:** Telegraph Hackathon Season II · **Track:** Evaluators · **Network:** Telegraph testnet (Ethereum Sepolia). This is not a mainnet or production claim.

A LoRA adapter for the `CONTRACT_OBLIGATION_AUDIT` judgment Intent. It scores contract-clause audits so that an answer that matches the clause scores higher than a fluent answer containing one decisive error: wrong party, dropped condition, wrong clock start, miscounted deadline, or an invented term.

## Artifact

| Field | Value |
|---|---|
| File | `CONTRACT_OBLIGATION_AUDIT.safetensors` |
| Size | 3,162,936 bytes |
| Keccak-256 | `0x366ed467b6c82e51701d9948719e33bb53f54f893f5a383318e7a224b37cc5a7` |
| SHA-256 | `c45f86d06a60117667966cfd918019ab9d484a869b659c874d6fc1fd3d46f8eb` |
| ABI | `lora-v2` (format_version 2), class `judgment` |
| Foundation | `minicheck-deberta-v3-large` (foundation_hash `675c4647…300c`) |
| LoRA | rank 8, alpha 16, targets `attn.query`, `attn.value`; 2-class reward head |
| Max tokens | 512 |

## Rubric

A strong audit:
1. captures every obligation and right in the clause
2. names the correct party
3. gets the strength of each duty right (shall = obligation, may = right, efforts = qualified duty)
4. gives exact timing: business vs calendar days, when the clock starts, greater-of vs lesser-of
5. keeps every condition, threshold, exception and notice requirement
6. invents nothing
7. gets any arithmetic right

A plausible but weak answer keeps the same format and makes exactly one of these errors.

## Data (`data/`)

- `seed_v1.jsonl`: 20 hand-written pairs
- `train_v2.jsonl`: 200 pairs from 30 clause families (92 family-and-error combinations). Dates, caps and deadlines are computed in code.
- `val_v2.jsonl`: 50 pairs from 10 clause families that do not appear in training (0 prompt overlap)
- `scripts/gen_v2.py`: regenerates `train_v2` and `val_v2` deterministically

Each line is `{"prompt", "chosen", "rejected"}`, and every rejected answer contains one error that can be checked against the clause text.

**Known shortcut:** the rejected answer is longer in 64% of training pairs and 68% of validation pairs, so a "pick the shorter answer" rule scores 64% / 68%. Any accuracy claim for this adapter should be read against that baseline.

## Results

_To be filled in with the final test numbers (Intent, test conditions, pair count, accuracy, shortcut baseline)._

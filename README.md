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

## Registration (Telegraph testnet, Ethereum Sepolia)

| Field | Value |
|---|---|
| Intent | `CONTRACT_OBLIGATION_AUDIT` |
| registrationId | `307` (returned by the dry run of the same call) |
| Transaction | [`0x45f5636f…c1222`](https://sepolia.etherscan.io/tx/0x45f5636fbb50b9e1e4b9d48b6a8158ea5973e4a90aed01fa211ba8c2de9c1222), block 12231696, status success |
| Author / fee address | `0xeC598CcD98291c77471291061b55c7ccc1f22Ab3` |
| wasmUrl | pinned raw URL of `CONTRACT_OBLIGATION_AUDIT.safetensors` at commit `3d0e250` |
| Runnable URL | `https://34-39-1-153.sslip.io/runnable` (Google Cloud e2-standard-4, europe-west2, `adapterexec` behind Caddy) |
| Registered | 2026-11-28, about 18:24 UTC |

Registration is not the same as being Active: the node still runs its compatibility checks and the hidden competition against the incumbent.

## Reproduce the runnable endpoint

- `deploy/create.sh`: run in Google Cloud Shell. Creates the static IP, firewall rule and VM.
- `deploy/setup.sh`: runs at VM boot. Builds the official kit, downloads and verifies the foundation, validates the adapter with `adapterbuild lora --score`, then serves it.
- `deploy/register.sh`: guided `registerWasm`. Checks both hashes, does a dry run, then registers only after confirmation.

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

Training used the official kit (`python -m float_runtime.train_adapter`, `telegraph-wasm-baseline`) in Google Colab on a Tesla T4, 28 Nov 2026.

| Item | Value |
|---|---|
| Base model | `lytang/MiniCheck-DeBERTa-v3-Large` @ `2f2d01a5` (788,482 trainable of 435,852,292 parameters) |
| Hyperparameters | LoRA rank 8, alpha 16, dropout 0.1; 3 epochs; max_length 512; batch 1 × grad_accum 16 |
| Data | `data/train_v2.jsonl` (200 pairs). The kit held out 30 at random, leaving **170 train / 30 validation** |
| **Pairwise accuracy (validation)** | **0.8667 (26 / 30)**, 95% Wilson CI 0.70–0.95 |
| Validation loss | 0.3095 (best epoch, epoch 2) |
| Shorter-answer baseline on the same 30 pairs | 0.5667 |
| Kit verdict | `PASS`; `beats_length_baseline: true`; negative memorisation 3.3% |
| Epoch log | val accuracy 0.8333 → 0.8333 → 0.8667; val loss 0.3194 → 0.3128 → 0.3095 |

**Disclosures**

- The kit's dataset gate **failed** on the full 200 pairs. The length shortcut was 67.2%, above the 65% limit (mean length: chosen 268, rejected 282 characters; surface probe 64%). The adapter was trained with `--skip-dataset-gate`. On the 30-pair validation split the shorter-answer rule scores 56.7%, so the 86.7% is well above it, but the training data still contains a length bias that the next data version should remove.
- The 30 validation pairs come from the same clause families as the training pairs. `data/val_v2.jsonl` (50 pairs from 10 unseen families) has **not yet been scored**, so cross-family generalisation is not yet measured.
- n = 30 is small; read the result through its confidence interval.

**Deployment checks (Google Cloud VM, 28 Nov 2026)**

- `adapterbuild lora --score` loaded the adapter on the released foundation and scored twice with identical bits; Keccak-256 `0x366ed467…cc5a7` matched.
- The public endpoint returned the same score on repeated requests (`3214879896` for the sample `[1,100,200,2]`) and reported matching `adapter_hash`, `foundation_hash` (`675c4647…300c`) and `tokenizer_hash` (`8bfb874b…c5d4`).

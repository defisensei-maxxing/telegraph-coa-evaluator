# Telegraph Evaluator Adapter: CONTRACT_OBLIGATION_AUDIT

**Event:** Telegraph Hackathon Season II · **Track:** Evaluators · **Network:** Telegraph testnet (Ethereum Sepolia). This is not a mainnet or production claim.

A LoRA adapter (current version: **v3**) for the `CONTRACT_OBLIGATION_AUDIT` judgment Intent. It scores contract-clause audits so that an answer that matches the clause scores higher than a fluent answer containing one decisive error: wrong party, dropped condition, wrong clock start, miscounted deadline, or an invented term.

## Artifacts

| | **v3 (current)** | v2 (first version, kept for the record) |
|---|---|---|
| File | `v3/CONTRACT_OBLIGATION_AUDIT.safetensors` | `CONTRACT_OBLIGATION_AUDIT.safetensors` |
| Keccak-256 | `0xca0ab5817e54ba5930becce6b63b30d8a844878eb2e3d0608f385ffe6fbbba74` | `0x366ed467b6c82e51701d9948719e33bb53f54f893f5a383318e7a224b37cc5a7` |
| SHA-256 | `298e62ea3764f7c93d76b04029e3e1a6c65f54f54269b88bd1f7995910d6c8b9` | `c45f86d06a60117667966cfd918019ab9d484a869b659c874d6fc1fd3d46f8eb` |
| Training data | `data/train_v3.jsonl` (292 pairs, length-balanced; the kit trains on 249 and holds out 43) | `data/train_v2.jsonl` (200 pairs) |
| Dataset gate | **PASS** | FAIL (trained with `--skip-dataset-gate`) |

Both: 3,162,936 bytes · ABI `lora-v2`, class `judgment` · foundation `minicheck-deberta-v3-large` (`675c4647…300c`) · LoRA rank 8, alpha 16, targets `attn.query`, `attn.value` · max 512 tokens.

## Registration (Telegraph testnet, Ethereum Sepolia)

| | **v3** | v2 |
|---|---|---|
| registrationId | **308** | 307 |
| Transaction | [`0x0fed7f13…3694`](https://sepolia.etherscan.io/tx/0x0fed7f1317cb06e79a023b4ecbf8dc50818684d0729a5457de21d58b6a643694) (block 12231868, success) | [`0x45f5636f…c1222`](https://sepolia.etherscan.io/tx/0x45f5636fbb50b9e1e4b9d48b6a8158ea5973e4a90aed01fa211ba8c2de9c1222) (block 12231696, success) |
| wasmUrl | raw URL of `v3/CONTRACT_OBLIGATION_AUDIT.safetensors` @ commit `a690b7a` | raw URL of `CONTRACT_OBLIGATION_AUDIT.safetensors` @ commit `3d0e250` |
| Runnable URL | `https://34-39-1-153.sslip.io/v3/runnable` | `https://34-39-1-153.sslip.io/runnable` |

Author / fee address: `0xeC598CcD98291c77471291061b55c7ccc1f22Ab3`. Both runnables are served by `adapterexec` behind Caddy on one Google Cloud e2-standard-4 VM (europe-west2), registered 28 Nov 2026. Registration is not the same as being Active: the node still runs compatibility checks and the hidden competition against the incumbent.

## Reproduce the runnable endpoint

- `deploy/create.sh`: Cloud Shell. Creates the static IP, firewall rule and VM.
- `deploy/setup.sh`: runs at VM boot. Builds the kit, downloads and verifies the foundation, validates v2 with `adapterbuild lora --score`, then serves it.
- `deploy/add_v3.sh`: validates v3 the same way and serves it at `/v3/runnable`.
- `deploy/register.sh`, `deploy/register_v3.sh`: guided `registerWasm`. Checks hashes and the endpoint, does a dry run, then registers only after confirmation.

## Quick verify (2 minutes, no setup)

**Network:** Telegraph testnet on Ethereum Sepolia (chain ID 11155111). Nothing here runs on mainnet.

1. Check the served file is the registered one:
   ```bash
   curl -sL https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/a690b7ad160e32f3fb6d69143eb1e848dcad405c/v3/CONTRACT_OBLIGATION_AUDIT.safetensors -o v3.safetensors
   sha256sum v3.safetensors        # 298e62ea3764f7c93d76b04029e3e1a6c65f54f54269b88bd1f7995910d6c8b9
   cast keccak < v3.safetensors    # 0xca0ab5817e54ba5930becce6b63b30d8a844878eb2e3d0608f385ffe6fbbba74
   ```
2. Call the live runnable endpoint (sample request):
   ```bash
   curl -s -X POST https://34-39-1-153.sslip.io/v3/runnable -H 'Content-Type: application/json' \
     -d '{"batch":[{"tokens":[1,100,200,2]}],"foundation_hash":"p","adapter_hash":"p","tokenizer_hash":"p"}'
   ```
   Expected result (identical on every call):
   ```json
   {"adapter_hash":"ca0ab5817e54ba5930becce6b63b30d8a844878eb2e3d0608f385ffe6fbbba74","foundation_hash":"675c4647469e021e184631ad5bf2b68ca518fcdc192100eee439a420a757300c","results":[{"score":3214843303}],"tokenizer_hash":"8bfb874b90f3b3ea9481289bf351eef77462f0935f526ea107f53789708cc5d4"}
   ```
   The hash fields are returned only when the request includes them, as Telegraph's node does. The endpoint stays up for the judging period.
3. Check the registration on Etherscan: [registrationId 308 transaction](https://sepolia.etherscan.io/tx/0x0fed7f1317cb06e79a023b4ecbf8dc50818684d0729a5457de21d58b6a643694).

**Regenerate the data:** `python3 scripts/gen_v3.py /tmp/out` reproduces `data/train_v3.jsonl` byte for byte (Python 3, standard library only). `scripts/gen_v2.py` does the same for `train_v2` and `val_v2`.

**Retrain:** in Google Colab (T4) with the official kit:
```
git clone https://github.com/telegraphprotocol/telegraph-wasm-baseline && cd telegraph-wasm-baseline
pip install -q -r requirements.txt && bash scripts/download-foundation.sh
python -m float_runtime.train_adapter --intent CONTRACT_OBLIGATION_AUDIT --data train_v3.jsonl --out runs/COA_v3
python tools/minicheck/export_adapter.py --peft runs/COA_v3/adapter --intent CONTRACT_OBLIGATION_AUDIT --class judgment --manifest foundation/foundation.json --max-tokens 512 --out runs/COA_v3/CONTRACT_OBLIGATION_AUDIT.safetensors
```
A retrained file will not be byte-identical, because GPU training is not bit-deterministic. The published file is the one validated and registered above.

## Costs

- One Google Cloud e2-standard-4 VM (europe-west2) runs both runnables, at about £0.11 an hour.
- Training took about 8 minutes on a Colab T4 (18:36 to 18:44 UTC in the v3 log), plus the base-model download.
- On-chain: Sepolia gas plus a test-USDC registration bond. Etherscan shows 0.1 USDC per registration. The bond is refundable on deregistration.

## Reused components and licences

- [telegraph-wasm-baseline](https://github.com/telegraphprotocol/telegraph-wasm-baseline) (MIT): the training kit, exporter, `adapterbuild` and `adapterexec`, used unmodified.
- [lytang/MiniCheck-DeBERTa-v3-Large](https://huggingface.co/lytang/MiniCheck-DeBERTa-v3-Large) @ `2f2d01a5`: the pinned base model, used through the kit. See its model card for licence terms.
- Telegraph's released foundation `minicheck-deberta-v3-large` (hash `675c4647…`): used at validation and serving time.
- Caddy for HTTPS, Foundry `cast` for registration, Google Cloud Compute Engine for hosting.
- Everything else (clause families, pairs, generators, deploy and registration scripts) was written for this entry during Season II.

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

- `train_v3.jsonl` (**current**): 292 pairs from 30 clause families, length-balanced. The rejected answer is longer in 47% of pairs. Generated by `scripts/gen_v3.py`.
- `train_v2.jsonl`: 200 pairs from the same families, where the rejected answer is longer in 64% of pairs. That is the source of v2's gate failure. Generated by `scripts/gen_v2.py`.
- `val_v2.jsonl`: 50 pairs from 10 clause families that appear in no training file (0 prompt overlap). This is the cross-family test. The rejected answer is longer in 68% of it.
- `seed_v1.jsonl`: 20 hand-written pairs.

Each line is `{"prompt", "chosen", "rejected"}`. Every rejected answer contains exactly one error that can be checked against the clause text: wrong party, dropped condition, dropped qualifier, wrong clock start, miscounted date, or an invented term. All dates, caps and deadlines are computed in code.

## Results

All numbers come from the official kit (`float_runtime.train_adapter`, `telegraph-wasm-baseline`) on a Colab Tesla T4, 28 Nov 2026. Base `lytang/MiniCheck-DeBERTa-v3-Large` @ `2f2d01a5`; LoRA rank 8, alpha 16, dropout 0.1; 3 epochs; lr 1e-4; max_length 512; batch 1 × grad_accum 16; 788,482 trainable parameters.

### Dataset gate (kit check on the training file)

| | v2 data | **v3 data** |
|---|---|---|
| Verdict | FAIL | **PASS** |
| Length shortcut ("pick the shorter answer") | 67.2% | **50.3%** |
| Surface probe (50% = no tell) | 64.0% | 62.1% |
| Held-out leak | 3.3% | 4.7% |
| Mean length, chosen / rejected | 268 / 282 | 280 / 276 |

### Accuracy

| Test | v2 | **v3** |
|---|---|---|
| Kit's random held-out split (same clause families) | 0.8667 (26/30), CI 0.70–0.95 | **0.8372 (36/43), CI 0.70–0.92** |
| Shorter-answer baseline on that split | 0.5667 | 0.5581 |
| **Cross-family:** `data/val_v2.jsonl`, 50 pairs from 10 clause families never seen in training | 0.78 (39/50), CI 0.65–0.87 | 0.76 (38/50), CI 0.63–0.86 |
| … pairs where the rejected answer is **shorter** (16) | 0.5625 (9/16) | **0.625 (10/16)** |
| … pairs where the rejected answer is longer (34) | 0.8824 (30/34) | 0.8235 (28/34) |

CI = 95% Wilson interval. The cross-family numbers were produced with the kit's own `evaluate()`, loading each saved adapter onto the pinned base.

**Why v3 is the registered version.** The two adapters are level overall. v2 was trained on data with a length bias and does best only when the wrong answer happens to be longer (a 32-point gap between the two subsets). v3 was trained on length-balanced data, passes the gate without a skip flag, and its gap is 20 points.

**Limitations.**

- The cross-family set itself has a length skew: the rejected answer is longer in 68% of it, giving a length baseline of 0.70 under the kit's tie rule. On that set neither adapter clears the kit's "baseline + 0.10" bar, so cross-family generalisation is the main open weakness.
- Every test set here is small, so read each result through its interval.
- All data is template-generated by one author.

**Next.** Write more clause families and clause wording, and add a length-balanced cross-family test set.

### Deployment checks (Google Cloud VM, 28 Nov 2026)

- **v3:** `adapterbuild lora --score` stage1 true, scored twice with identical bits (`0xc02b887a`), Keccak `0xca0ab581…bba74`. The public `/v3/runnable` endpoint returned `3214843303` on repeated requests and reported matching adapter, foundation and tokenizer hashes.
- **v2:** the same checks passed, with Keccak `0x366ed467…cc5a7` and score `3214879896`.

### Cross-test on another team's live miner (3 Dec)

Praman Desk's Miner #6314 sent 8 live `CONTRACT_OBLIGATION_AUDIT_GENERAL` answers. Each was paired with a one-error copy and scored by evaluator 308 on the live endpoint. **Result: 3 of 8** pairs ranked correctly. The adapter caught a large invented-facts error but was close to indifferent to single-number or single-party edits in the miner's output format. Pipeline check on the 50 unseen-family pairs reproduced the kit's 38/50. Full table, method and limits: [`data/crosstest/RESULTS.md`](data/crosstest/RESULTS.md).

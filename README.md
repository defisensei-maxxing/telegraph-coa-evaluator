# Contract obligation audits on Telegraph: four products

**Telegraph Hackathon Season II** · Mission **04 Legal** · Intent family `CONTRACT_OBLIGATION_AUDIT` · Telegraph testnet (Ethereum Sepolia). Nothing here is a mainnet or production claim.


**▶ All four demos play in the browser:** https://34-39-1-153.sslip.io/files/demos/

The products share one repository but are **separate entries**, each with its own demo, evidence and walkthrough video:

| # | Product | Track | Status (6 Dec 2026) | Video |
|---|---|---|---|---|
| 1 | [**Release Check**](#1-release-check-track-01-apps): checks a contract before money moves | 01 Apps | **Live**, 16 paid runs and 32 Telegraph receipts on Sun 6 Dec | [▶ watch](https://34-39-1-153.sslip.io/files/demos/#release-check) (2:24) |
| 2 | [**Miner #6351**](#2-miner-6351-track-02-miners): specialist contract auditor | 02 Miners | **Approved** (4/5), active, routable, paid | [▶ watch](https://34-39-1-153.sslip.io/files/demos/#miner-6351) (2:15) |
| 3 | [**Eval material**](#3-eval-material-track-03-evaluators): 40 hard contract-audit pairs | 03 Evaluators | **40/40 accepted**, 0 rejected | [▶ watch](https://34-39-1-153.sslip.io/files/demos/#eval-material) (2:08) |
| 4 | [**Adapter #806**](#4-adapter-806-track-03-evaluators): judge for contract audits | 03 Evaluators | Node test 28/29 (96.6%), rejected by the 2-pair margin | [▶ watch](https://34-39-1-153.sslip.io/files/demos/#adapter-806) (2:03) |

How they work together: Release Check **buys** answers from Telegraph miners, including #6351. #6351 **sells** answers. The eval material and adapter #806 are the **scoring** side that decides which answers are good. Every figure below comes from the node, the app log or a script in this repo.

---

## 1. Release Check (Track 01 Apps)

**Live app:** https://34-39-1-153.sslip.io/app · **Code:** [`app/`](app/) · **Video:** [▶ watch](https://34-39-1-153.sslip.io/files/demos/#release-check)

**The problem.** Escrow and milestone payments are often released on one reviewer's word, increasingly an AI's. One wrong answer and the money leaves too early.

**What it does.** Paste the contract terms and what actually happened. Release Check:
1. buys a **routed** `CONTRACT_OBLIGATION_AUDIT_GENERAL` audit on Telegraph, where the node picks the best-ranked miner;
2. buys a **second, independent** audit from a different miner (a direct ask, with #6351 preferred);
3. pays for each from **its own escrow** (EIP-191 signed `X-PAYMENT`, receipt in `X-PAYMENT-RESPONSE`);
4. answers **RELEASE** only when both audits say *Compliant*. Any breach, disagreement or missing audit means **HOLD**, with the reasons and both receipts shown.

**Wrong intelligence caught before money moves (live run, Sun 6 Dec 2026, 09:18:41 UTC).** The contract required 500 laptops before USD 400,000 was paid, and 420 were delivered. ChainSight #6204 said **Non-compliant**. Our own miner #6351, before its fix, said **Compliant**, which was wrong. The audits disagreed, so the app returned **HOLD**: *"Held for human review before money moves."* Receipts: `0x930804da…f0b9` (6204) and `0x20938fb1…bb55` (6351), epoch 130.

**Evidence**

| | |
|---|---|
| Paid runs, Sun 6 Dec | **16** (32 Telegraph receipts, escrow rail, epoch 130) |
| Price / speed | 0.02 test USDC per check (2 × 0.01), about 13–17 s |
| Final 6-case re-run | **6/6** match the expected outcome (3 RELEASE / 3 HOLD), with both audits agreeing in every case ([cases](app/sample_checks.jsonl), [runner](deploy/app_runs.py)) |
| Payer (app escrow) | `0xE1323Ae7196b181FFDeDff4092086c58879eC1c9` |
| Run log (live) | https://34-39-1-153.sslip.io/app/api/runs |
| Receipt proof | each receipt links to `/v1/blocks/{epoch}/deliveries/{receipt}` once the epoch closes |

**Commercial use cases:** escrow release, trade assurance, procurement and verified deliveries, SLA penalties (late-delivery damages, uptime credits). The same flow fits marketplaces paying sellers, platforms releasing milestone payments, and procurement teams paying suppliers.

**Limits.** Testnet only. The audits are evidence for a human reviewer, not legal advice. The contract text is capped at 2,000 characters by the Intent schema.

**Run it yourself:** `deploy/app_setup.sh` (VM: venv, agent key, systemd, Caddy), `deploy/fund_app.sh` (escrow deposit, asks for confirmation).

---

## 2. Miner #6351 (Track 02 Miners)

**Endpoint:** `https://34-39-1-153.sslip.io/miner/contract-audit` · **Code:** [`miner/`](miner/) · **Spec:** [`miner/miner.yaml`](miner/miner.yaml) · **Video:** [▶ watch](https://34-39-1-153.sslip.io/files/demos/#miner-6351)

*Sensei Contract Obligation Auditor*, serving `CONTRACT_OBLIGATION_AUDIT_GENERAL` at a minimum price of 0.01 USDC.

**What it does.** It reads every obligation in the contract and does the legal arithmetic deterministically:
- late-delivery damages with caps and grace periods;
- SLA uptime budgets and measured uptime;
- minimum purchases per period;
- notice periods, late-payment interest and overdue payments;
- quantity shortfalls.

Clause-only questions get a full clause audit (duties, rights, prohibitions, deadlines, conditions). Open questions with no contract text get a reasoned answer.

**Validation, the honest path.** The first two attempts scored **2/5**: most of the node's real questions carry no contract text, and the engine returned an empty "Unclear". We read the logged questions, rebuilt the engine, and it was **approved on 5 Dec 2026 at 22:03:33 UTC, passing 4 of 5 graded questions** (3 needed). It is active and routable. Live record: https://devnode.telegraphprotocol.com/api/miners/6351/validation

**Paid traffic.** It gave the second opinion in all **16** Release Check runs on 6 Dec (epoch 130 receipts). The first sample run exposed **4 wrong answers**: a quantity shortfall, an LD clause worded "of the contract price per day", a measured-uptime SLA, and a "no report has been submitted" status. All were fixed and redeployed, and the re-run scored **6/6**. On 6 Dec a live test found that liquidated damages ignored a grace period (17 days late with a 5-day grace returned 17 chargeable days, not 12); fixed in `879ea2f` and redeployed the same evening. Regression suite: **320/320** verdicts on generated scenarios ([`miner/test_engine.py`](miner/test_engine.py)).

**Run it:** `deploy/miner_setup.sh <ref>` (systemd + Caddy), `deploy/register_miner.sh`, `deploy/update_miner.sh`.

---

## 3. Eval material (Track 03 Evaluators)

**Data:** [`data/evalpool/coa_hard_v1.jsonl`](data/evalpool/coa_hard_v1.jsonl) · **Generator:** [`scripts/gen_evalpool.py`](scripts/gen_evalpool.py) · **Upload:** [`deploy/evalpool_submit.sh`](deploy/evalpool_submit.sh) · **Video:** [▶ watch](https://34-39-1-153.sslip.io/files/demos/#eval-material)

**Why.** The node's own adapter test (epoch 126) showed the base model scoring **29/29** on the current pool. The pool is too easy to tell good judges from bad ones.

**What.** 40 new preference pairs for `CONTRACT_OBLIGATION_AUDIT`. Each rejected answer is fluent and well formatted but makes **exactly one** realistic legal-arithmetic mistake, across 10 families: minimum-purchase carry-forward, liquidated damages with grace and cap, business-day notice, SLA credit tiers, late-payment interest, order of precedence, cure period, auto-renewal window, confidentiality survival, force-majeure extension.

**Quality.** Every figure is computed by the generator, and every row carries a `truth` reference answer. Maximum prompt-to-prompt similarity is 0.51, and trigram overlap with our training data is 0.15. Provenance is honestly marked `synthetic`.

**Result.** Uploaded on 6 Dec 2026 at 09:12 UTC from `0xeC598CcD98291c77471291061b55c7ccc1f22Ab3`: **40 received, 40 accepted, 0 rejected**. The intent's pool now has **3 submitters** (minimum 3). Rows become *eligible* at the next epoch rollover. Status: https://devnode.telegraphprotocol.com/api/evalpool/status?intent_id=CONTRACT_OBLIGATION_AUDIT

---

## 4. Adapter #806 (Track 03 Evaluators)

**Runnable:** `https://34-39-1-153.sslip.io/v4/runnable` · **File:** `https://34-39-1-153.sslip.io/files/v4/CONTRACT_OBLIGATION_AUDIT.safetensors` · **Video:** [▶ watch](https://34-39-1-153.sslip.io/files/demos/#adapter-806)

A LoRA judgment adapter for the family `CONTRACT_OBLIGATION_AUDIT`, trained on Telegraph's new fine-tuned foundation `ec915083…b726` (717 training rows; [`scripts/build_v4.py`](scripts/build_v4.py)).

- Keccak-256: `0x54ceadc6a36a135d741f72dded11e1225bbe67625392b86519b0e563c1f915ed`
- Registered on 5 Dec 2026 as registrationId **806**, tx `0x50f369ca…4e1` (block 12278029). Guided script: [`deploy/register_v4.sh`](deploy/register_v4.sh).

| 50 held-out pairs | Base model alone | **v4** |
|---|---|---|
| No reference | 54% | **78%** |
| With reference | 58% | **92%** |

**Node test (epoch 126):** **28 of 29 pairs (96.6%)**. Rejected only because the foundation scored a perfect 29/29 on the same sample, and a replacement must win by 2 pairs: *"lost the competition … won 28 of 29 pairs, not at least 2 more than the foundation … at 29 of 29"*. Live record: https://devnode.telegraphprotocol.com/engine/validator/v1/wasm/806. That finding is why we built the harder eval material in section 3.

Earlier versions: v2 (#307) and v3 (#308, rejected at 60% on the old foundation). Details are in [`docs/ADAPTER_V2_V3.md`](docs/ADAPTER_V2_V3.md).

---

## Infrastructure and reproducibility

- One Google Cloud e2-standard-4 VM (europe-west2) runs Caddy plus the app, the miner and adapterexec v4. All of it stays online through judging.
- Walkthrough videos: `media/`. They were rendered from HTML motion scenes (`media/film-src/`), with real app UI re-rendered at 2× from real run data, an ElevenLabs voiceover, and ElevenLabs sound and music.
- Wallet (testnet): `0xeC598CcD98291c77471291061b55c7ccc1f22Ab3`, the author of the adapters, miner and eval material.

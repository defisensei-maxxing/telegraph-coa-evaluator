# Submission kit: CONTRACT_OBLIGATION_AUDIT Evaluator Adapter

Telegraph Hackathon Season II · Evaluators track · Telegraph testnet (Ethereum Sepolia)

## Project details

- **Name:** CONTRACT_OBLIGATION_AUDIT Evaluator Adapter
- **Track:** Evaluators
- **Intent:** `CONTRACT_OBLIGATION_AUDIT` (class `judgment`)
- **Repo:** https://github.com/defisensei-maxxing/telegraph-coa-evaluator
- **registrationId (v3, current):** 308 · **Tx:** https://sepolia.etherscan.io/tx/0x0fed7f1317cb06e79a023b4ecbf8dc50818684d0729a5457de21d58b6a643694
- **Runnable URL (v3):** https://34-39-1-153.sslip.io/v3/runnable
- Earlier v2 registration, kept for the record: 307 · https://sepolia.etherscan.io/tx/0x45f5636fbb50b9e1e4b9d48b6a8158ea5973e4a90aed01fa211ba8c2de9c1222
- **Network:** Telegraph testnet. This is not a mainnet or production claim. Status after registration depends on the node's checks.
- **Cost to run:** one Google Cloud e2-standard-4 VM (about £0.11/hour) plus a refundable test-USDC bond (0.1 USDC per registration on Etherscan).

## Public summary (about 130 words)

Contract audits fail in quiet ways. An answer can look clean and still name the wrong party, drop a condition, start a deadline clock on the wrong day, or invent a remedy the clause never grants. This adapter teaches Telegraph's MiniCheck-DeBERTa evaluator to prefer the audit that matches the clause over a fluent one with a single decisive error.

It is a rank-8 LoRA adapter for the `CONTRACT_OBLIGATION_AUDIT` judgment Intent, trained on length-balanced preference pairs from 30 clause families (292 in the file; the kit used 249 for training and held out 43). It passes the kit's dataset gate: a pick-the-shorter-answer rule scores 50.3%. It reaches **83.7% pairwise accuracy** on the kit's held-out split (36/43, baseline 55.8%) and **76%** on 50 pairs from 10 clause families it never saw. It is registered on Telegraph testnet (registrationId 308) with a live, deterministic runnable endpoint.

## Demo script (about 3 minutes)

**0:00–0:20 · Problem.** Show one clause and two audits side by side, for example the indemnity pair where the rejected answer silently drops one of Buyer's conditions. Say: "Both look professional. Only one matches the clause. The evaluator has to catch that."

**0:20–0:50 · Rubric and data.** Show the rubric in the README, then `data/train_v3.jsonl`. Say: "Each wrong answer has exactly one checkable error. Dates and caps are computed in code. That's 292 pairs from 30 clause families, length-balanced, plus 50 test pairs from 10 families held out entirely."

**0:50–1:40 · Training, and the fix (Colab).** Show the first run's gate result: FAIL, length shortcut 67.2%. Say: "The kit caught a length bias in my first dataset, so I rebuilt it." Then show the v3 run: gate PASS, shortcut 50.3%, and the final JSON with pairwise accuracy 0.8372 against a 0.5581 length baseline.

**1:40–2:05 · Honest generalisation check.** Show the cross-family cell: v3 at 0.76 on unseen families, and 0.625 against 0.5625 for v2 on the pairs where the wrong answer is shorter. Say: "v3 relies less on length. Cross-family generalisation is still the main limitation, and I'm stating it openly."

**2:05–2:35 · Validation and hosting.** In Cloud Shell, show `adapterbuild lora` reporting "stage1 true" and "scored twice" for Keccak `0xca0ab581…`. Run the curl against `/v3/runnable` and show that `adapter_hash` matches and the score repeats.

**2:35–3:00 · On-chain and next.** Open the Etherscan transaction for registrationId 308. Say: "It's registered on Telegraph testnet, with the adapter pinned to an immutable commit. Next: more clause families and a length-balanced cross-family test set."

## X post (draft)

> Built a Telegraph Evaluator Adapter for CONTRACT_OBLIGATION_AUDIT 📜
>
> It teaches the MiniCheck evaluator to catch audits that look right but name the wrong party, drop a condition or start the deadline clock on the wrong day.
>
> Passes the kit's dataset gate · 83.7% pairwise accuracy on held-out pairs (vs 55.8% shorter-answer baseline) · live on testnet, registrationId 308.
>
> github.com/defisensei-maxxing/telegraph-coa-evaluator

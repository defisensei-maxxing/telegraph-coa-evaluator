# Submission kit: CONTRACT_OBLIGATION_AUDIT Evaluator Adapter

Telegraph Hackathon Season II · Evaluators track · Telegraph testnet (Ethereum Sepolia)

## Project details

- **Name:** CONTRACT_OBLIGATION_AUDIT Evaluator Adapter
- **Track:** Evaluators
- **Intent:** `CONTRACT_OBLIGATION_AUDIT` (class `judgment`)
- **Repo:** https://github.com/defisensei-maxxing/telegraph-coa-evaluator
- **registrationId:** 307 · **Tx:** https://sepolia.etherscan.io/tx/0x45f5636fbb50b9e1e4b9d48b6a8158ea5973e4a90aed01fa211ba8c2de9c1222
- **Runnable URL:** https://34-39-1-153.sslip.io/runnable
- **Network:** Telegraph testnet. This is not a mainnet or production claim. Status after registration depends on the node's checks.
- **Cost to run:** one Google Cloud e2-standard-4 VM (about £0.11/hour) plus the refundable $5 test-USDC bond.

## Public summary (about 120 words)

Contract audits fail in quiet ways. An answer can look clean and still name the wrong party, drop a condition, start a deadline clock on the wrong day, or invent a remedy the clause never grants. This adapter teaches Telegraph's MiniCheck-DeBERTa evaluator to prefer the audit that matches the clause over a fluent one with a single decisive error.

It is a rank-8 LoRA adapter for the `CONTRACT_OBLIGATION_AUDIT` judgment Intent, trained on 200 preference pairs from 30 clause families. Every error in the pairs can be checked against the clause text, and all dates, caps and deadlines were computed in code. On the kit's held-out split it reached **86.7% pairwise accuracy (26/30)**, against **56.7%** for a pick-the-shorter-answer baseline. It is registered on Telegraph testnet (registrationId 307) with a live, deterministic runnable endpoint.

## Demo script (about 3 minutes)

**0:00–0:20 · Problem.** Show one clause and two audits side by side, for example the indemnity pair where the rejected answer silently drops one of Buyer's conditions. Say: "Both look professional. Only one matches the clause. Miners can be wrong in exactly this way, so the evaluator has to catch it."

**0:20–0:50 · Rubric and data.** Show the rubric in the README, then `data/train_v2.jsonl`. Say: "Each rejected answer has exactly one checkable error: wrong party, dropped condition, wrong clock start, a miscounted deadline, an invented term. Dates and caps are computed in code, not typed by hand. That's 200 pairs from 30 clause families, plus 50 validation pairs from 10 families held out entirely."

**0:50–1:30 · Training (Colab).** Scroll the notebook output. Show the dataset gate result honestly: "The kit's gate flagged a length shortcut of 67.2%, so I trained with the skip flag and measured it directly." Then show the final JSON: pairwise accuracy 0.8667, length baseline 0.5667, verdict PASS.

**1:30–2:10 · Validation and hosting.** In Cloud Shell, show the VM setup log line where `adapterbuild lora` loaded the adapter, "scored twice", and printed Keccak `0x366ed467…`. Run the curl against `https://34-39-1-153.sslip.io/runnable` with the probe hashes, and show that `adapter_hash` equals the Keccak and the score is identical across runs.

**2:10–2:40 · On-chain.** Open the Etherscan transaction: status success, block 12231696. Say: "Registered on Telegraph testnet as registrationId 307, with the adapter pinned to an immutable GitHub commit."

**2:40–3:00 · Limits and next.** Say: "Thirty validation pairs is small, and the 95% interval is 70 to 95 percent. Cross-family accuracy on the 50 held-out pairs is next, along with a length-balanced v3 dataset that passes the gate without the skip flag."

## X post (draft)

> Built a Telegraph Evaluator Adapter for CONTRACT_OBLIGATION_AUDIT 📜
>
> It teaches the MiniCheck evaluator to catch audits that look right but name the wrong party, drop a condition or start the deadline clock on the wrong day.
>
> 86.7% pairwise accuracy on held-out pairs (vs 56.7% shorter-answer baseline). Live on testnet, registrationId 307.
>
> github.com/defisensei-maxxing/telegraph-coa-evaluator

"""Compose train_v4.jsonl for the node's hidden test.

The node tests on ~30 pairs drawn evenly from 11+ independent contributors, so v4 is
trained for breadth, not one house style:
  A. v3 clause audits (292), half with their prompt rewritten in plain styles.
  B. Provider-style status audits from gen_v4.py (305), a share rendered in the
     intent's response schema (verdict / obligations / clauses / summary).
  C. Relevance pairs: the right audit vs a fluent audit of a DIFFERENT contract
     (length-neutral, so it teaches "answer this contract", not "be long").
  D. Quality pairs: a complete audit vs a vague, evasive or padded non-audit, with
     lengths balanced so neither side is reliably longer.
Held out, never used here: data/val_v2.jsonl and data/crosstest/pairs.jsonl.
"""
import json, random, re, os, sys
R = random.Random(1205)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
load = lambda p: [json.loads(l) for l in open(os.path.join(D, p))]
v3 = load("train_v3.jsonl"); prov = load("provider_v4.jsonl")

def clause_of(p):
    m = re.search(r"Contract text: (.*?)\nTask:", p, re.S)
    return m.group(1).strip() if m else p

PLAIN = [
    lambda c: f"Audit this contract clause: {c}",
    lambda c: f"{c}\n\nWhat obligations, rights, deadlines and exceptions does this create, and for whom?",
    lambda c: f"Extract every obligation from this clause, with the party it binds and any deadline or condition.\n\n{c}",
    lambda c: f"Contract excerpt:\n\"{c}\"\nList who owes what, by when, and under which conditions.",
    lambda c: f"Review the following term and summarise each party's duties: {c}",
]
def plain(p): return R.choice(PLAIN)(clause_of(p))

def items(ans):
    return [re.sub(r"^\d+\.\s*", "", l).strip() for l in ans.split("\n") if re.match(r"^\d+\.", l.strip())]

VERD = re.compile(r"\((Compliant|Partially compliant|Non-compliant|Unclear)\)|Verdict is (Compliant|Partially compliant|Non-compliant|Unclear)|AUDIT VERDICT: ([A-Z /-]+)\.")
def schema(ans):
    m = VERD.search(ans); v = next((g for g in (m.groups() if m else []) if g), None)
    v = {"NON-COMPLIANT": "Non-compliant", "CONTRACT BREACH / DELAY": "Non-compliant"}.get(v, v) or "Non-compliant"
    body = re.sub(r"^(CONTRACT (OBLIGATION|SLA) AUDIT \([^)]*\):|AUDIT VERDICT: [A-Z /-]+\.)\s*", "", ans).strip()
    parts = [p.strip() for p in re.split(r" \| |(?<=\.) (?=[A-Z])", body) if p.strip()]
    obl = [p for p in parts if re.search(r"OB-\d|shall|must|owed|Duty|deadline|Uptime|P1|Interest|Liquidated|Notice", p)] or parts[:2]
    summ = parts[0] if parts else body
    return (f"Verdict: {v}\nObligations:\n" + "\n".join(f"- {o}" for o in obl[:5]) + f"\nSummary: {summ}")

out = []
# A
for r in v3:
    p = plain(r["prompt"]) if R.random() < 0.5 else r["prompt"]
    out.append({"prompt": p, "chosen": r["chosen"], "rejected": r["rejected"], "src": "A"})
# B
for r in prov:
    c, j = r["chosen"], r["rejected"]
    if R.random() < 0.35: c, j = schema(c), schema(j)
    if c != j: out.append({"prompt": r["prompt"], "chosen": c, "rejected": j, "src": "B"})
# C: relevance (wrong contract), same style on both sides
pool = v3 + prov
for r in R.sample(pool, 140):
    other = R.choice([x for x in pool if x is not r and ("Contract text:" in x["prompt"]) == ("Contract text:" in r["prompt"])])
    p = plain(r["prompt"]) if ("Contract text:" in r["prompt"] and R.random() < 0.5) else r["prompt"]
    out.append({"prompt": p, "chosen": r["chosen"], "rejected": other["chosen"], "src": "C"})
# D: quality (vague / evasive / padded), length-balanced
EVASIVE = ["This clause creates obligations for the parties and should be reviewed by qualified counsel before relying on it.",
           "I can't give legal advice. Please consult a lawyer about what this contract requires.",
           "The parties must comply with the terms of the agreement as written. Further review is recommended.",
           "Overall the clause appears standard and balanced; no specific issues stand out.",
           "Compliance depends on the facts. More information would be needed to give a view."]
PAD = ["It is important to read the whole agreement, as other clauses may affect how this one operates in practice.",
       "Contract terms like this are common in commercial agreements and are generally enforceable if clearly drafted.",
       "Parties should keep good records and communicate in writing to avoid disputes.",
       "Courts usually interpret such provisions according to their ordinary meaning and commercial purpose.",
       "Legal advice should be taken where the stakes are significant."]
for r in R.sample(v3, 90) + R.sample(prov, 60):
    c = r["chosen"]; cl = clause_of(r["prompt"])
    kind = R.choice(["vague", "evasive", "padded", "padded"])
    if kind == "vague":
        first = re.split(r"(?<=[.;])\s", cl)[0][:140]
        rej = f"In short, {first[0].lower() + first[1:]} " + R.choice(PAD)
    elif kind == "evasive":
        rej = R.choice(EVASIVE)
    else:  # padded: generic commentary at least as long as the real audit, no actual audit
        bits = R.sample(PAD, len(PAD)); rej = R.choice(EVASIVE) + " " + " ".join(bits)
        while len(rej) < len(c): rej += " " + R.choice(PAD)
    p = plain(r["prompt"]) if ("Contract text:" in r["prompt"] and R.random() < 0.5) else r["prompt"]
    out.append({"prompt": p, "chosen": c, "rejected": rej, "src": "D"})

# reference answers (kit 2026-12-05: the node shows the judge "### Reference" next to the answer).
# A terse reference, not a copy of `chosen`, so the model learns to judge against it rather than
# copy it. ~35% of rows keep no reference: the node falls back to the two-part input for those.
VERD2 = re.compile(r"(Compliant|Partially compliant|Non-compliant|Unclear|NON-COMPLIANT|CONTRACT BREACH)")
FACT = re.compile(r"(?:USD|EUR|GBP|INR|AUD|SGD) [\d,]+(?:\.\d+)?|\d{4}-\d{2}-\d{2}|\d+(?:\.\d+)?%|\b\d+(?:\.\d+)? ?(?:days?|d|min|h|units)\b|\b(?:MET LATE|MET|OVERDUE|PENDING|BREACH|VALID|LATE)\b")
def terse(ans):
    its = items(ans)
    if its:
        keep = its if len(its) <= 3 else R.sample(its, max(2, int(len(its) * 0.7)))
        return "Key obligations: " + "; ".join(re.sub(r"\.$", "", x) for x in keep) + "."
    m = VERD2.search(ans); v = m.group(1) if m else None
    v = {"NON-COMPLIANT": "Non-compliant", "CONTRACT BREACH": "Non-compliant"}.get(v, v)
    facts = []
    for f in FACT.findall(ans):
        if f not in facts: facts.append(f)
    parties = []
    for w in re.findall(r"\b(Vendor|Customer|Supplier|Buyer|Contractor|Owner|Consultant|Client|Developer|Company|Agency|Brand|Licensor|Licensee|Seller|Purchaser|Service Provider|Manufacturer|Distributor)\b", ans):
        if w not in parties: parties.append(w)
    out_ = f"Expected verdict: {v or 'see facts'}."
    if parties: out_ += " Party bound: " + ", ".join(parties[:2]) + "."
    if facts: out_ += " Key figures: " + ", ".join(facts[:10]) + "."
    return out_
for r in out:
    r["truth"] = terse(r["chosen"]) if R.random() < 0.65 else ""

# dedupe identical rejected texts beyond 2 uses (gate: no single rejected > 2%)
seen = {}; final = []
for r in out:
    k = r["rejected"].strip(); seen[k] = seen.get(k, 0) + 1
    if seen[k] <= 3 and r["chosen"] != r["rejected"]: final.append(r)
R.shuffle(final)
with open(os.path.join(D, "train_v4.jsonl"), "w") as f:
    for r in final:
        row = {k: r[k] for k in ("prompt", "chosen", "rejected")}
        if r["truth"]: row["truth"] = r["truth"]
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
with open(os.path.join(D, "train_v4_sources.jsonl"), "w") as f:
    for r in final: f.write(json.dumps({"src": r["src"]}) + "\n")
from collections import Counter
print(len(final), Counter(r["src"] for r in final))

"""v4 data: Provider-style status audits.

v3 learned clause-paraphrase answers. Live miners return status audits: a verdict,
obligation lines with due dates and day counts, money arithmetic, SLA budgets.
This generator writes one-error pairs in that answer style, from fresh randomized
scenarios (parties, dates, amounts, currencies). It never reads the cross-test
cases; check_overlap.py verifies there is no prompt overlap with them.

Usage: python3 scripts/gen_v4.py OUTDIR   (standard library only, seed fixed)
"""
import json, random, re, sys, os, datetime as dt, calendar

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
R = random.Random(20261205)

PAIRS = [("Vendor", "Customer"), ("Supplier", "Buyer"), ("Contractor", "Owner"), ("Consultant", "Client"),
         ("Developer", "Company"), ("Agency", "Brand"), ("Licensor", "Licensee"), ("Seller", "Purchaser"),
         ("Service Provider", "Customer"), ("Manufacturer", "Distributor")]
ORGS = ["Northwind Ltd", "Orbital Foods", "Kestrel Labs", "Harbor Freight Co", "Lumen Health", "Quarry Logistics",
        "Tidewater Inc", "Granite Analytics", "Pinecrest Media", "Solace Energy", "Vantage Retail", "Copperleaf GmbH",
        "Meridian Pharma", "Atlas Robotics", "Bluefin Systems", "Cedar & Rowe LLP", "Driftwood Studios", "Everline Telecom"]
CUR = ["USD", "EUR", "GBP", "INR", "AUD", "SGD"]
GOODS = [("units", "units"), ("pallets of packaging", "pallets"), ("laptops", "laptops"), ("solar panels", "panels"),
         ("sensor kits", "kits"), ("tonnes of steel", "tonnes"), ("server racks", "racks")]
DELIV = ["design spec", "beta release", "data migration plan", "security assessment", "final report", "user manual",
         "test plan", "pilot deployment", "training materials", "integration API", "monthly KPI report", "site survey"]

def d0(): return dt.date(2025, 6, 1) + dt.timedelta(days=R.randrange(0, 560))
def iso(d): return d.isoformat()
def long(d): return f"{d.day} {d.strftime('%B %Y')}"
def anyfmt(d): return R.choice([iso, long])(d)
def money(c, x):
    if c == "INR":
        s = f"{x:,}"
        return f"INR {s}"
    return f"{c} {x:,}"
def pct(x): return (f"{x:.1f}".rstrip('0').rstrip('.')) + "%"

def verdict_word(over, late, open_, pend):
    if over or open_: return "Non-compliant" if over else "Partially compliant"
    if late: return "Partially compliant"
    return "Compliant"

# ---------------------------------------------------------------- families
def fam_deliverables():
    A, B = R.choice(PAIRS); o1, o2 = R.sample(ORGS, 2)
    eff = d0(); k = R.choice([2, 2, 3]); names = R.sample(DELIV, k)
    dues = sorted(eff + dt.timedelta(days=R.randrange(30, 200)) for _ in range(k))
    asof = dues[-1] + dt.timedelta(days=R.randrange(-20, 160))
    facts, lines, st = [], [], []
    for i, (n, due) in enumerate(zip(names, dues)):
        r = R.random()
        if r < 0.35:
            done = due - dt.timedelta(days=R.randrange(0, 15)); s = ("MET", 0)
        elif r < 0.6:
            done = due + dt.timedelta(days=R.randrange(2, 40)); s = ("MET LATE", (done - due).days)
        else:
            done = None
            s = ("OVERDUE", (asof - due).days) if asof > due else ("PENDING", (due - asof).days)
        if done and done > asof: done = None; s = ("OVERDUE", (asof - due).days) if asof > due else ("PENDING", (due - asof).days)
        facts.append(f"{n} delivered {anyfmt(done)}" if done else f"{n} not yet delivered")
        st.append(s); lines.append((n, due))
    over = [i for i, s in enumerate(st) if s[0] == "OVERDUE"]
    late = [i for i, s in enumerate(st) if s[0] == "MET LATE"]
    pend = [i for i, s in enumerate(st) if s[0] == "PENDING"]
    met = [i for i, s in enumerate(st) if s[0] == "MET"]
    v = verdict_word(over, late, [], pend)
    obl = " and ".join(f"{n} by {anyfmt(d)}" for n, d in lines)
    prompt = R.choice([
        f"Agreement dated {iso(eff)} between {o1} and {o2}: {A} shall deliver {obl}. Status as of {iso(asof)}: {'; '.join(facts)}. Flag overdue items.",
        f"Check obligations. {A} must deliver {obl}. As of {long(asof)}: {'; '.join(facts)}.",
        f"Contract obligation audit: under the SOW signed {long(eff)}, {A} is to deliver {obl}. Current status ({iso(asof)}): {'; '.join(facts)}. Which items are overdue?"])
    def tag(s):
        return {"MET": "MET", "MET LATE": f"MET LATE ({s[1]}d)", "OVERDUE": f"OVERDUE ({s[1]}d)", "PENDING": f"PENDING ({s[1]}d left)"}[s[0]]
    def build(st, party=A, verdict=v):
        over = [i for i, s in enumerate(st) if s[0] == "OVERDUE"]
        head = f"CONTRACT OBLIGATION AUDIT ({verdict}): {k} obligations extracted. "
        if over:
            head += f"{len(over)} of {k} obligations OVERDUE as of {iso(asof)}: " + ", ".join(
                f"OB-{i+1} ({party} shall deliver {lines[i][0]} by {iso(lines[i][1])}, due {iso(lines[i][1])}, {st[i][1]} days late)" for i in over) + ". "
        else:
            c = lambda name: sum(1 for s in st if s[0] == name)
            head += f"No overdue obligations as of {iso(asof)} ({c('MET')} met, {c('MET LATE')} met late, {c('PENDING')} pending). "
        body = " | ".join(f"OB-{i+1} deliverable: {party} shall deliver {n} by {iso(d)} due {iso(d)} -> {tag(st[i])}" for i, (n, d) in enumerate(lines))
        return head + body
    good = build(st)
    errs = []
    cnt = [i for i, s in enumerate(st) if s[0] in ("OVERDUE", "MET LATE", "PENDING") and s[1] > 3]
    if cnt:
        i = R.choice(cnt); s2 = list(st); n = st[i][1]
        bad_n = R.choice([n + 30, n + 31, n - 30, n * 10 if n < 30 else n + 61, n + 7])
        if bad_n > 0: s2[i] = (st[i][0], bad_n); errs.append(("miscounted", build(s2)))
    if late:
        i = R.choice(late); s2 = list(st); s2[i] = ("MET", 0)
        errs.append(("status", build(s2, verdict="Compliant" if not over and len(late) == 1 and not pend else v)))
    if over:
        i = R.choice(over); s2 = list(st); s2[i] = ("PENDING", R.randrange(3, 40))
        errs.append(("status", build(s2, verdict=verdict_word([j for j in over if j != i], late, [], pend))))
    errs.append(("party", build(st, party=B)))
    flip = {"Compliant": "Non-compliant", "Non-compliant": "Compliant", "Partially compliant": "Compliant"}[v]
    errs.append(("verdict", build(st, verdict=flip)))
    return prompt, good, errs

def fam_payment():
    A, B = R.choice(PAIRS); c = R.choice(CUR); amt = R.choice([4500, 8000, 12500, 25000, 40000, 75000, 120000])
    N = R.choice([10, 14, 30, 45, 60, 90]); trig_name = R.choice(["delivery", "invoice date", "acceptance", "completion"])
    trig = d0(); due = trig + dt.timedelta(days=N); asof = due + dt.timedelta(days=R.randrange(-25, 50))
    paid = None
    if R.random() < 0.45:
        paid = trig + dt.timedelta(days=R.randrange(5, N + 30))
        if paid > asof: paid = None
    gq = R.choice(GOODS); qty = R.choice([50, 100, 250, 500, 1200])
    tword = {"delivery": f"{gq[0]} delivered on {anyfmt(trig)}", "invoice date": f"invoice issued {anyfmt(trig)}",
             "acceptance": f"deliverables accepted {anyfmt(trig)}", "completion": f"works completed {anyfmt(trig)}"}[trig_name]
    pfact = f"{B} paid {money(c, amt)} on {anyfmt(paid)}" if paid else "payment still outstanding"
    prompt = R.choice([
        f"{A} agrees to deliver {qty} {gq[0]} and {B} will pay {money(c, amt)} within {N} days of {trig_name}. Status as of {long(asof)}: {tword}; {pfact}.",
        f"Audit: {B} shall pay {money(c, amt)} within {N} days of {trig_name}. Facts as of {iso(asof)}: {tword}; {pfact}.",
        f"Payment clause: {money(c, amt)} payable by {B} to {A} within {N} days after {trig_name}. As of {iso(asof)}: {tword}; {pfact}. Is {B} compliant?"])
    def st(due):
        if paid: return ("MET", 0) if paid <= due else ("MET LATE", (paid - due).days)
        return ("OVERDUE", (asof - due).days) if asof > due else ("PENDING", (due - asof).days)
    def tag(s):
        return {"MET": "MET", "MET LATE": f"MET LATE ({s[1]}d)", "OVERDUE": f"OVERDUE ({s[1]}d)", "PENDING": f"PENDING ({s[1]}d left)"}[s[0]]
    def build(due, payer=B, amount=amt, verdict=None):
        s = st(due); v = verdict or {"MET": "Compliant", "MET LATE": "Partially compliant", "OVERDUE": "Non-compliant", "PENDING": "Compliant"}[s[0]]
        lead = (f"1 of 1 obligations OVERDUE as of {iso(asof)}: OB-1 ({payer} shall pay {money(c, amount)}, due {iso(due)}, {s[1]} days late). "
                if s[0] == "OVERDUE" else f"No overdue obligations as of {iso(asof)}. ")
        return (f"CONTRACT OBLIGATION AUDIT ({v}): 1 obligation extracted. " + lead +
                f"OB-1 payment: {payer} will pay {money(c, amount)} within {N} days of {trig_name} [{money(c, amount)}] due {iso(due)} -> {tag(s)} | Payment schedule total: {money(c, amount)}.")
    good = build(due)
    wrong_anchor = R.choice([asof, trig + dt.timedelta(days=N - 5), trig - dt.timedelta(days=R.choice([3, 5, 7])) + dt.timedelta(days=N), trig + dt.timedelta(days=N + 30)])
    errs = [("clock", build(wrong_anchor)), ("party", build(due, payer=A)),
            ("amount", build(due, amount=R.choice([amt * 10, amt // 10 if amt >= 10000 else amt * 2, amt + 5000])))]
    s = st(due)
    flip = "Compliant" if s[0] in ("OVERDUE", "MET LATE") else "Non-compliant"
    errs.append(("verdict", build(due, verdict=flip)))
    return prompt, good, errs

def fam_ld():
    A, B = R.choice(PAIRS); c = R.choice(CUR); val = R.choice([50000, 80000, 100000, 150000, 240000, 500000])
    rate = R.choice([0.25, 0.5, 1.0, 2.0]); cap = R.choice([5, 8, 10, 15]); due = d0()
    delay = R.randrange(3, 40); act = due + dt.timedelta(days=delay)
    po = f"PO-{R.choice(['NX','QT','LM','RV','ZK'])}-{R.randrange(1000, 9999)}"
    gq = R.choice(GOODS); qty = R.choice([40, 100, 250, 600])
    prompt = R.choice([
        f"Audit contract obligation: {po} requires delivery of {qty} {gq[0]} by {iso(due)} under a {money(c, val)} order, with {pct(rate)} per day liquidated damages capped at {cap}% for late delivery. Actual delivery occurred on {iso(act)}.",
        f"{A} must deliver {qty} {gq[0]} by {long(due)}. Contract value {money(c, val)}. Liquidated damages: {pct(rate)} of contract value per day of delay, maximum {cap}%. Goods arrived {long(act)}. Compute LDs.",
    ])
    raw = round(delay * rate, 2); capped = min(raw, cap); ld = round(val * capped / 100)
    def build(days=delay, apply_cap=True, payer=A, payee=B):
        r_ = round(days * rate, 2); cp = min(r_, cap) if apply_cap else r_; amt = round(val * cp / 100)
        capnote = f" (capped at {cap}%)" if (apply_cap and r_ > cap) else (f" (within {cap}% cap)" if apply_cap else "")
        return (f"AUDIT VERDICT: CONTRACT BREACH / DELAY. Delivery delayed by {days} days. Liquidated damages: {days} days x {pct(rate)}/day = {pct(r_)} of {money(c, val)}{capnote} = {money(c, amt)}. "
                f"Payable by {payer} to {payee}.")
    good = build()
    errs = [("miscounted", build(days=R.choice([delay + 30, delay + 1, delay - 1 if delay > 4 else delay + 2, delay + 10]))),
            ("party", build(payer=B, payee=A))]
    if raw > cap: errs.append(("dropped_cap", build(apply_cap=False)))
    else:
        # cap not binding: wrong error is applying a fictitious lower cap
        low = max(1, int(raw) - 1)
        errs.append(("invented", good.replace(f"(within {cap}% cap) = {money(c, ld)}", f"(capped at {low}%) = {money(c, round(val*low/100))}")))
    return prompt, good, errs

def fam_minimum():
    A, B = R.choice(PAIRS); per = R.choice(["quarter", "month", "year"]); mn = R.choice([500, 1000, 2000, 5000, 12000])
    act = int(mn * R.choice([0.6, 0.7, 0.75, 0.8, 0.9, 0.95, 1.1, 1.25])); price = R.choice([12, 25, 50, 80, 140]); c = R.choice(CUR)
    lab = {"quarter": f"Q{R.randrange(1,5)} {R.choice([2025,2026])}", "month": R.choice(["March", "June", "September", "November"]) + " 2026", "year": "2025"}[per]
    carry = R.random() < 0.3
    cf = (" Any shortfall may be carried forward to the next " + per + "." if carry else "")
    prompt = R.choice([
        f"Volume commitment: the order book requires {B} to take a minimum of {mn:,} units each {per}, priced at {price} {c} per unit.{cf} Units taken in {lab}: {act:,}. Is {B} in breach?",
        f"Take-or-pay review. Minimum {per}ly offtake for {B}: {mn:,} units ({c} {price} each).{cf} Recorded offtake for {lab} = {act:,} units."])
    short = mn - act
    def build(sh=short, carry_txt=None, party=B):
        ct = carry_txt if carry_txt is not None else ("allowed to the next " + per if carry else "not provided")
        if sh <= 0:
            return (f"CONTRACT OBLIGATION AUDIT (Compliant): Duty: {party} buys at least {mn:,} units per {per}. {lab}: {act:,} units vs minimum {mn:,} -> met, surplus {-sh:,}. Carry-forward: {ct}.")
        p_ = round(100 * sh / mn); v = "Partially compliant" if "allowed" in ct else "Non-compliant"
        tail = (f" The {sh:,}-unit shortfall rolls into the next {per} and must be made up then." if "allowed" in ct
                else f" {lab} is a breach: the minimum is measured per {per} and the shortfall cannot be cured by later purchases.")
        return (f"CONTRACT OBLIGATION AUDIT ({v}): Duty: {party} buys at least {mn:,} units per {per}. {lab}: {act:,} units vs minimum {mn:,} -> shortfall {sh:,} ({p_}% short), "
                f"value {c} {sh*price:,}. Carry-forward: {ct}." + tail)
    good = build()
    errs = [("party", build(party=A))]
    if short > 0:
        errs.append(("miscounted", build(sh=short + R.choice([100, 250, mn // 10, -50 if short > 100 else 75]))))
        if not carry: errs.append(("invented", build(carry_txt="allowed for one " + per)))
        else: errs.append(("dropped", build(carry_txt="not provided")))
    else:
        errs.append(("invented", good.replace("Carry-forward:", f"Surplus credited at {c} {price}/unit. Carry-forward:")))
    return prompt, good, errs

def fam_sla():
    t = R.choice([99.0, 99.5, 99.9, 99.95, 99.99]); days = R.choice([30, 31]); budget = round((100 - t) / 100 * days * 1440, 2)
    down = round(budget * R.choice([0.3, 0.6, 0.9, 1.4, 2.5, 4.0]), 1); obs = round(100 * (1 - down / (days * 1440)), 4)
    p1 = R.choice([2, 4, 8]); p1obs = round(p1 * R.choice([0.5, 0.9, 1.6]), 1)
    prompt = R.choice([
        f"Hosting agreement guarantees {t}% monthly uptime and {p1}-hour P1 resolution. Observed month ({days} days): {down} minutes downtime and {p1obs}h P1 resolution.",
        f"SLA audit: target availability {t}% per {days}-day month; P1 incidents resolved within {p1} hours. Actual: {down} min downtime, worst P1 took {p1obs} hours."])
    def build(b=budget, o=obs, verdict=None):
        up_ok = down <= b; p1_ok = p1obs <= p1
        v = verdict or ("Compliant" if up_ok and p1_ok else "Non-compliant")
        return (f"CONTRACT SLA AUDIT ({v}): Uptime {'MET' if up_ok else 'BREACH'}: observed {o}% vs target {t}% over {days}d ({down} min downtime vs {b} min allowed). "
                f"P1 resolution {'MET' if p1_ok else 'BREACH'}: {p1obs}h vs {p1}h.")
    good = build()
    errs = [("miscounted", build(b=round(budget * 10, 2))), ("miscounted", build(o=round(100 * (1 - down / (days * 144)), 4)))]
    up_ok = down <= budget; p1_ok = p1obs <= p1
    errs.append(("verdict", build(verdict="Non-compliant" if (up_ok and p1_ok) else "Compliant")))
    return prompt, good, errs

def fam_unclear():
    A, B = R.choice(PAIRS); N = R.choice([14, 30, 45, 60]); M = R.choice([7, 10, 15, 30]); c = R.choice(CUR)
    clause = R.choice([
        f"{A} may suspend the service if fees remain unpaid {N} days after the due date, provided it has first given {M} days' notice in writing.",
        f"{A} shall respond to Severity 1 tickets within {R.choice([1,2,4])} hours and provide monthly service reports by the {M}th business day.",
        f"{B} must give {N} days' written notice before terminating for convenience; {A} must return all {B} data within {M} days of termination.",
        f"{A} shall maintain insurance of at least {money(c, R.choice([1000000, 2000000, 5000000]))} and provide certificates on request within {M} days."])
    prompt = R.choice([f"Audit contract obligations: {clause}", f"Check compliance: {clause}"])
    ex = "; ".join(x.strip() for x in re.split(r"[.;]\s", clause.rstrip(".")) if x.strip())
    head = f"Extracted obligations: {ex}. "
    good = head + R.choice(["Verdict is Unclear: the text states obligations but gives no performance facts (dates, payments, incidents) needed to decide compliance.",
                            "Verdict is Unclear because no actual performance, delivery dates or payment timestamps are supplied."])
    bad1 = head + f"Verdict is Non-compliant: {R.choice([B, A])} missed the deadline by {R.choice([9, 15, 21])} days and no cure notice was given."
    bad2 = head + "Verdict is Compliant: all obligations were performed on time."
    return prompt, good, [("invented", bad1), ("invented", bad2)]

def fam_interest():
    A, B = R.choice(PAIRS); c = R.choice(CUR); amt = R.choice([20000, 50000, 120000, 200000, 350000])
    credit = R.choice([30, 45, 60]); over = R.randrange(10, 90); rate = R.choice([1.0, 1.5, 2.0])
    interest = round(amt * rate / 100 * over / 30)
    prompt = (f"Invoice of {money(c, amt)} from {A} to {B}, payable within {credit} days. Late payment interest {pct(rate)} per month (pro rata). "
              f"The invoice is now {over} days past the {credit}-day credit period.")
    def build(payer=B, days=over):
        it = round(amt * rate / 100 * days / 30)
        return (f"AUDIT VERDICT: NON-COMPLIANT. {payer} has not paid {money(c, amt)}; {days} days overdue beyond the {credit}-day credit period. "
                f"Interest owed by {payer}: {pct(rate)}/month x {days}/30 months = {money(c, it)}.")
    good = build()
    errs = [("party", build(payer=A)), ("miscounted", build(days=over + credit))]
    return prompt, good, errs

def fam_notice():
    A, B = R.choice(PAIRS); N = R.choice([30, 60, 90]); ren = d0() + dt.timedelta(days=200)
    sent = ren - dt.timedelta(days=N + R.choice([-25, -10, -3, 2, 9, 20]))
    deadline = ren - dt.timedelta(days=N); ok = sent <= deadline
    prompt = R.choice([
        f"The agreement renews automatically on {iso(ren)} unless either party gives at least {N} days' written notice of non-renewal. {B} sent notice on {iso(sent)}. Is the notice valid?",
        f"Non-renewal requires {N} days' prior written notice before the renewal date of {long(ren)}. Notice from {B} was received {long(sent)}. Audit."])
    gap = (ren - sent).days
    def build(dl=deadline, g=gap):
        valid = sent <= dl
        return (f"CONTRACT OBLIGATION AUDIT ({'Compliant' if valid else 'Non-compliant'}): Notice deadline = {iso(ren)} minus {N} days = {iso(dl)}. "
                f"Notice sent {iso(sent)} ({g} days before renewal) -> {'VALID, agreement ends on ' + iso(ren) if valid else 'LATE, agreement renews on ' + iso(ren)}.")
    good = build()
    errs = [("clock", build(dl=ren - dt.timedelta(days=N - R.choice([10, 15, 30]))))]
    errs.append(("miscounted", build(g=gap + R.choice([10, 30, -5]))))
    errs = [e for e in errs if e[1] != good]
    return prompt, good, errs

FAMS = [(fam_deliverables, 60), (fam_payment, 55), (fam_ld, 40), (fam_minimum, 35), (fam_sla, 30),
        (fam_unclear, 30), (fam_interest, 25), (fam_notice, 30)]

def main():
    rows, seen = [], set()
    for fn, n in FAMS:
        made = 0; tries = 0
        while made < n and tries < n * 20:
            tries += 1
            p, g, errs = fn()
            errs = [(k, b) for k, b in errs if b != g]
            if not errs or p in seen: continue
            seen.add(p)
            # keep length balanced: prefer whichever direction is behind
            lo = sum(len(r["rejected"]) > len(r["chosen"]) for r in rows); sh = sum(len(r["rejected"]) < len(r["chosen"]) for r in rows)
            want = (lambda b: len(b) > len(g)) if lo <= sh else (lambda b: len(b) < len(g))
            pref = [e for e in errs if want(e[1])]
            k, b = R.choice(pref if pref and R.random() < 0.85 else errs)
            rows.append({"prompt": p, "chosen": g, "rejected": b, "family": fn.__name__, "error": k})
            made += 1
    R.shuffle(rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "provider_v4.jsonl"), "w") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    longer = sum(len(r["rejected"]) > len(r["chosen"]) for r in rows); eq = sum(len(r["rejected"]) == len(r["chosen"]) for r in rows)
    print(f"{len(rows)} pairs; rejected longer {longer} ({100*longer/len(rows):.0f}%), equal {eq}")
    from collections import Counter
    print(Counter(r["family"] for r in rows)); print(Counter(r["error"] for r in rows))

if __name__ == "__main__":
    main()

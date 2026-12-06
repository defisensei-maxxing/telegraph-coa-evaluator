"""Hard evaluation material for CONTRACT_OBLIGATION_AUDIT (eval pool, preference pairs).

The node's adapter test showed the foundation scoring 29/29 on the current pool: its
rejected answers are easy to spot. These pairs are built to separate models: each
rejected answer is fluent and well formed but makes ONE realistic legal-arithmetic
mistake (wrong cap, ignored grace or cure period, carry-forward misapplied, calendar vs
business days, precedence clause ignored, survival period miscounted...).

Every figure is computed by this script, so chosen answers are exact. Scenarios are
synthetic and marked as such. Wording is independent of scripts/gen_v4.py (training
data); scripts/check_evalpool_overlap.py verifies there is no near-duplicate prompt.

Usage: python3 scripts/gen_evalpool.py OUT.jsonl
"""
import json, random, sys, datetime as dt

R = random.Random(8122026)
ORGS = ["Ashgrove Textiles", "Brightwater Utilities", "Corvid Security", "Dunmore Bakeries", "Elmstead Clinics",
        "Fernhill Logistics", "Galloway Paints", "Hollins Aerospace", "Ironbridge Foundry", "Juniper Schools Trust",
        "Kingsmere Hotels", "Larkspur Biotech", "Marlow Shipping", "Newgate Printing", "Oakham Dairy",
        "Penrose Software", "Quayside Marinas", "Redfern Mining", "Saltash Ferries", "Thornbury Vineyards"]
CUR = ["GBP", "USD", "EUR", "CAD", "NZD"]
URL = "https://github.com/defisensei-maxxing/telegraph-coa-evaluator/blob/main/scripts/gen_evalpool.py"

def two(): return R.sample(ORGS, 2)
def day(d): return f"{d.day} {d.strftime('%B %Y')}"
def m(c, x): return f"{c} {x:,.2f}".replace(".00", "")
def base(): return dt.date(2026, 1, 5) + dt.timedelta(days=R.randrange(0, 300))

def bizdays_after(d, n):
    while n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d

rows = []
VAR = {}
def v(fam, *opts):
    i = VAR.get(fam, 0); VAR[fam] = i + 1
    return opts[i % len(opts)]
def add(fam, prompt, chosen, rejected, truth):
    rows.append({"prompt": prompt, "truth": truth, "chosen": chosen, "rejected": rejected, "label_kind": "preference_pair",
                 "intent_id": "CONTRACT_OBLIGATION_AUDIT",
                 "provenance": {"source_kind": "synthetic", "source_url": URL}, "_family": fam})

# 1. minimum purchase across quarters, with / without carry-forward
def f_minimum():
    a, b = two(); q = R.choice([500, 800, 1200, 2000]); short = R.randrange(1, 4) * q // 10
    got1 = q - short; got2 = q + short + R.randrange(1, 3) * q // 20
    carry = R.random() < 0.5
    cl = (f"{b} shall purchase at least {q:,} units from {a} in each calendar quarter."
          + (" Any purchases above the quarterly minimum may be carried forward to satisfy a shortfall in the immediately preceding quarter." if carry
             else " Each quarter is assessed separately; purchases in one quarter do not count towards any other quarter."))
    p = v("minimum",
        f"{cl} {b} bought {got1:,} units in Q1 and {got2:,} units in Q2. Was {b} in breach of the minimum purchase obligation for Q1?",
        f"Supply agreement, clause 6: {cl} Order history: January-March {got1:,} units; April-June {got2:,} units. Does the first quarter count as a shortfall breach?",
        f"Quick check please. Our distributor {b} has this term with us ({a}): '{cl}' They ordered {got1:,} in the first quarter and then {got2:,} in the second. Are they in breach for the first quarter or not?",
        f"Minimum volume commitment. {cl} Reported volumes: Q1 = {got1:,}; Q2 = {got2:,}. State whether {b} breached the Q1 commitment and explain how the second-quarter volume is treated.")
    if carry:
        ch = (f"No. Q1 fell {short:,} units short of the {q:,}-unit minimum, but Q2's surplus of {got2 - q:,} units may be carried back to the "
              f"immediately preceding quarter, which covers the {short:,}-unit gap. With the carry-back, Q1 is satisfied and there is no breach.")
        rj = (f"Yes. {b} bought only {got1:,} units in Q1, {short:,} below the {q:,}-unit minimum. The Q2 surplus cannot repair an earlier "
              f"quarter, so Q1 is a breach of the minimum purchase obligation.")
    else:
        ch = (f"Yes. Q1 purchases of {got1:,} units fell {short:,} short of the {q:,}-unit minimum. The clause assesses each quarter separately, "
              f"so the Q2 surplus of {got2 - q:,} units does not cure Q1. {b} breached the obligation for Q1.")
        rj = (f"No. Across Q1 and Q2 {b} bought {got1 + got2:,} units against a combined minimum of {2 * q:,}, so the Q2 surplus offsets the "
              f"Q1 shortfall and there is no breach.")
    add("minimum", p, ch, rj, (f"Q1 breach: no (carry-back of {got2 - q:,} surplus units covers the {short:,} shortfall)." if carry else f"Q1 breach: yes ({short:,} units short; quarters assessed separately, no carry-back)."))

# 2. liquidated damages with grace period and cap
def f_ld():
    a, b = two(); c = R.choice(CUR); val = R.choice([80000, 150000, 240000, 400000]); rate = R.choice([0.5, 1.0])
    cap = R.choice([5, 8, 10]); grace = R.choice([3, 5, 7]); due = base(); late = R.randrange(grace + 2, grace + 25)
    arr = due + dt.timedelta(days=late); billable = late - grace
    raw = billable * rate; pctv = min(raw, cap); amt = val * pctv / 100
    ldc = (f"{rate}% of the contract price for each day of delay after a grace period of {grace} days, capped at {cap}% of the contract price")
    p = v("ld",
        f"{a} must deliver the equipment to {b} by {day(due)}. Contract price {m(c, val)}. Liquidated damages: {ldc}. Delivery took place on {day(arr)}. How much in liquidated damages does {a} owe?",
        f"Delay damages question. Purchase order value: {m(c, val)}. Agreed delivery date: {day(due)}. Actual handover: {day(arr)}. The LD clause reads: '{ldc}.' Work out the amount {b} can claim from {a}.",
        f"We ({b}) received our machinery on {day(arr)} although the contract said {day(due)}. The deal was worth {m(c, val)} and the late-delivery clause is {ldc}. What can we deduct from {a}'s final invoice?",
        f"Compute the liquidated damages. Supplier: {a}. Contract sum: {m(c, val)}. Due: {day(due)}. Delivered: {day(arr)}. Rate and limits: {ldc}.")
    capped = raw > cap
    ch = (f"Delivery was {late} days late; the first {grace} days are a grace period, so {billable} days are chargeable. "
          f"{billable} x {rate}% = {raw:g}%" + (f", which exceeds the {cap}% cap, so damages are {cap}%" if capped else f", within the {cap}% cap") +
          f". {a} owes {b} {m(c, amt)}.")
    nog = min(late * rate, cap)
    if abs(nog - pctv) > 1e-9:  # mistake: ignore the grace period
        rj = (f"Delivery was {late} days late. At {rate}% per day that is {late * rate:g}%" + (f", limited to the {cap}% cap" if late * rate > cap else "") +
              f", so {a} owes {b} {m(c, val * nog / 100)} in liquidated damages.")
    else:  # mistake: ignore the cap
        rj = (f"After the {grace}-day grace period, {billable} days are chargeable: {billable} x {rate}% = {raw:g}% of {m(c, val)}, so {a} owes {b} "
              f"{m(c, val * raw / 100)} in liquidated damages.")
    add("ld", p, ch, rj, f"LDs = {m(c, amt)} ({billable} chargeable days after {grace}-day grace x {rate}% = {raw:g}%" + (f", capped at {cap}%)." if capped else ", under cap)."))

# 3. notice in business days
def f_notice():
    a, b = two(); n = R.choice([10, 15, 20]); sent = base()
    while sent.weekday() > 4: sent += dt.timedelta(days=1)
    eff = bizdays_after(sent, n); wrong = sent + dt.timedelta(days=n)
    if wrong == eff: wrong = sent + dt.timedelta(days=n + 2)
    rule = (f"{n} business days' written notice; business days exclude Saturdays and Sundays, and the notice period starts the day after the notice is received")
    p = v("notice",
        f"Either party may terminate the services agreement between {a} and {b} by giving {rule}. {a} served notice that {b} received on {sent.strftime('%A')} {day(sent)}. On what date does termination take effect? Ignore public holidays.",
        f"Termination for convenience requires {rule}. Our termination letter to {b} was delivered on {sent.strftime('%A')} {day(sent)}. When is the last day of the contract? There are no public holidays in the period.",
        f"{b} got a termination notice from {a} on {day(sent)} (a {sent.strftime('%A')}). Clause 14.2 says termination needs {rule}. What is the effective termination date, ignoring bank holidays?",
        f"Calculate the end date. Notice clause: {rule}. Notice received: {sent.strftime('%A')} {day(sent)}. Parties: {a} (sender) and {b} (recipient). No holidays fall in the window.")
    ch = (f"Counting {n} business days from the day after receipt, skipping weekends, the notice period ends on {eff.strftime('%A')} {day(eff)}. "
          f"Termination takes effect on {day(eff)}; {b} must keep performing until then.")
    rj = (f"Adding {n} days to the date of receipt, the notice period ends on {wrong.strftime('%A')} {day(wrong)}, so termination takes effect "
          f"on {day(wrong)}.")
    add("notice", p, ch, rj, f"Termination effective {day(eff)} ({n} business days counted from the day after receipt).")

# 4. SLA service credit tiers
def f_sla():
    a, b = two(); c = R.choice(CUR); fee = R.choice([12000, 20000, 36000]); days = 30
    tiers = [(99.9, 0), (99.0, 10), (95.0, 25), (0, 50)]
    down = R.choice([50, 90, 300, 500, 800, 1500, 2500])
    up = 100 * (1 - down / (days * 1440))
    cr = next(t[1] for t in tiers if up >= t[0])
    nxt = {0: 10, 10: 25, 25: 50, 50: 25}[cr]
    tb = ("99.9% or more, no credit; at least 99.0% but below 99.9%, 10% credit; at least 95.0% but below 99.0%, 25% credit; below 95.0%, 50% credit")
    p = v("sla",
        f"{a} provides hosting to {b} for a monthly fee of {m(c, fee)}. Uptime commitment per 30-day month: {tb}. In a 30-day month the service was down for {down} minutes in total. What service credit is {b} entitled to?",
        f"SLA dispute. Monthly charge {m(c, fee)}. Credit table (uptime in a 30-day month): {tb}. Incident log for the month adds up to {down} minutes of outage. Which band applies and what is the credit?",
        f"Our provider {a} had {down} minutes of total downtime last month (30 days). We pay {m(c, fee)} a month and the SLA says: {tb}. How much credit should {b} receive?",
        f"Service credit calculation for {b}. Fee: {m(c, fee)} per month. Measured outage: {down} minutes over a 30-day month. Availability bands: {tb}.")
    ch = (f"A 30-day month has 43,200 minutes. {down} minutes of downtime gives uptime of {up:.3f}%, which falls in the "
          + {0: "99.9%-or-more band, so no credit is due", 10: "99.0%-99.9% band, so the credit is 10%", 25: "95.0%-99.0% band, so the credit is 25%",
             50: "below-95.0% band, so the credit is 50%"}[cr] + f": {m(c, fee * cr / 100)}.")
    rj = (f"With {down} minutes of downtime the uptime was about {up:.2f}%, so {b} gets a {nxt}% credit of {m(c, fee * nxt / 100)} on the monthly fee.")
    add("sla", p, ch, rj, f"Uptime {up:.3f}%; credit {cr}% = {m(c, fee * cr / 100)}.")

# 5. late payment interest, simple, from day after due date
def f_interest():
    a, b = two(); c = R.choice(CUR); amt = R.choice([18000, 45000, 72000, 120000]); rate = R.choice([4, 6, 8, 12])
    inv = base(); terms = R.choice([30, 45, 60]); due = inv + dt.timedelta(days=terms); paid = due + dt.timedelta(days=R.randrange(20, 120))
    late = (paid - due).days; intr = amt * rate / 100 * late / 365
    wrong_days = (paid - inv).days; wr = amt * rate / 100 * wrong_days / 365
    ir = (f"simple interest at {rate}% a year, calculated daily on a 365-day year from the day after the due date until payment")
    p = v("interest",
        f"{b} must pay {a}'s invoice dated {day(inv)} within {terms} days. Overdue sums carry {ir}. The invoice of {m(c, amt)} was paid on {day(paid)}. How much interest is owed?",
        f"Late payment. Invoice {m(c, amt)} issued {day(inv)}, payment terms {terms} days, settled {day(paid)}. The contract charges {ir}. What interest can {a} claim?",
        f"{a} invoiced us ({b}) {m(c, amt)} on {day(inv)} with {terms}-day terms. We paid on {day(paid)}. They are asking for interest under a clause providing {ir}. What is the correct figure?",
        f"Work out the late-payment interest. Amount: {m(c, amt)}. Invoice date: {day(inv)}. Credit period: {terms} days. Paid: {day(paid)}. Interest clause: {ir}.")
    ch = (f"The due date was {day(due)}. Payment on {day(paid)} was {late} days late. Interest = {m(c, amt)} x {rate}% x {late}/365 = {m(c, round(intr, 2))}.")
    rj = (f"From the invoice date to payment is {wrong_days} days, so interest = {m(c, amt)} x {rate}% x {wrong_days}/365 = {m(c, round(wr, 2))}.")
    add("interest", p, ch, rj, f"Due {day(due)}; {late} days late; interest {m(c, round(intr, 2))}.")

# 6. conflicting deadlines: order of precedence
def f_precedence():
    a, b = two(); d1 = R.choice([14, 21, 30]); d2 = R.choice([45, 60]); start = base()
    gen, sch = (d2, d1) if R.random() < 0.5 else (d1, d2)
    p = v("precedence",
        f"The general terms between {a} and {b} say the final report is due {gen} days after kickoff. Schedule 2 says the final report is due {sch} days after kickoff. Clause 1.4: if the general terms and a Schedule conflict, the Schedule prevails. Kickoff was on {day(start)}. When is the final report due, and which provision governs?",
        f"Conflicting deadline. Main body, clause 9: report within {gen} days of project start. Statement of Work, section 3: report within {sch} days of project start. Order of precedence clause: the Statement of Work prevails over the main body. Project start: {day(start)}. What is the binding deadline?",
        f"{a}'s contract with {b} gives two different dates for the deliverable: {gen} days from kickoff in the master terms, {sch} days from kickoff in the project schedule. There is an order-of-precedence clause putting schedules above the master terms. Kickoff happened {day(start)}. Which date counts?",
        f"Determine the governing due date. Kickoff: {day(start)}. General conditions: {gen} days. Special conditions: {sch} days. Precedence: special conditions override general conditions where they differ.")
    ch = (f"The two provisions conflict, and clause 1.4 gives priority to the Schedule. The binding deadline is {sch} days after kickoff: "
          f"{day(start + dt.timedelta(days=sch))}. The {gen}-day period in the general terms does not apply.")
    early = min(gen, sch)
    rj = (f"Where two deadlines conflict the stricter one should be followed to be safe, so the report is due {early} days after kickoff, on "
          f"{day(start + dt.timedelta(days=early))}." if early != sch else
          f"The general terms set the main deadline and the Schedule only adds detail, so the report is due {gen} days after kickoff, on "
          f"{day(start + dt.timedelta(days=gen))}.")
    add("precedence", p, ch, rj, f"Schedule/special terms prevail: due {sch} days after kickoff, {day(start + dt.timedelta(days=sch))}.")

# 7. cure period before breach / termination right
def f_cure():
    a, b = two(); cure = R.choice([10, 14, 30]); notice = base(); fixed_after = R.choice([cure - 3, cure + 4])
    fixed = notice + dt.timedelta(days=fixed_after); deadline = notice + dt.timedelta(days=cure)
    cc = (f"{a} may terminate if {b} commits a material breach and fails to remedy it within {cure} days of receiving written notice describing the breach")
    p = v("cure",
        f"{cc}. {b} received such a notice on {day(notice)} and remedied the breach on {day(fixed)}. Can {a} terminate for this breach?",
        f"Termination right check. Clause: '{cc}.' Breach notice received: {day(notice)}. Breach fixed: {day(fixed)}. Is the termination right available?",
        f"We ({a}) sent {b} a breach notice that they received on {day(notice)}. They sorted the problem out on {day(fixed)}. Our contract says we may terminate if a material breach is not remedied within {cure} days of written notice. Can we still terminate?",
        f"Assess whether {a} may end the contract. Cure period: {cure} days from receipt of a written breach notice. Notice received {day(notice)}; remedy completed {day(fixed)}.")
    if fixed <= deadline:
        ch = (f"No. The cure window ran until {day(deadline)}. {b} remedied the breach on {day(fixed)}, within the window, so the termination right "
              f"never arose.")
        rj = (f"Yes. {b} committed a material breach and {a} served written notice, which is enough to give {a} the right to terminate.")
    else:
        ch = (f"Yes. The cure window ended on {day(deadline)}. The remedy on {day(fixed)} came {fixed_after - cure} days too late, so the "
              f"termination right arose once the window closed and later repair does not remove it.")
        rj = (f"No. {b} remedied the breach on {day(fixed)}. Once the breach is fixed there is nothing left to terminate for, so {a} cannot terminate.")
    add("cure", p, ch, rj, (f"No termination right: remedied {day(fixed)}, within cure window ending {day(deadline)}." if fixed <= deadline else f"Termination right arose: cure window ended {day(deadline)}, remedy {day(fixed)} was late."))

# 8. auto-renewal with non-renewal notice window
def f_renewal():
    a, b = two(); end = base() + dt.timedelta(days=200); win = R.choice([30, 60, 90])
    cutoff = end - dt.timedelta(days=win); sent = cutoff + dt.timedelta(days=R.choice([-6, 5]))
    p = v("renewal",
        f"The subscription between {a} and {b} ends on {day(end)} and renews automatically for 12 months unless either party gives written notice of non-renewal at least {win} days before the end date. {b} sent notice of non-renewal received on {day(sent)}. Does the subscription renew?",
        f"Auto-renewal. Current term expires {day(end)}. Evergreen clause: renews for a further 12 months unless written non-renewal notice is received {win} or more days before expiry. Non-renewal notice from {b} arrived {day(sent)}. Renewed or not?",
        f"{b} wants out of its {a} contract, which runs to {day(end)} and rolls over for a year unless someone gives {win} days' written notice before the end date. Their notice reached {a} on {day(sent)}. Are they locked in for another year?",
        f"Determine whether the agreement rolls over. Expiry: {day(end)}. Required notice: at least {win} days before expiry, in writing. Notice received: {day(sent)}. Parties: {a} and {b}.")
    if sent <= cutoff:
        ch = (f"No. Notice had to arrive by {day(cutoff)}, {win} days before {day(end)}. It arrived on {day(sent)}, in time, so the subscription ends on "
              f"{day(end)} and does not renew.")
        rj = (f"Yes. Notice received on {day(sent)} is inside the final {win} days before the end date, which is too late, so it renews for 12 months.")
    else:
        ch = (f"Yes. The last day for notice was {day(cutoff)}. Notice received on {day(sent)} was {(sent - cutoff).days} days late, so the subscription "
              f"renews for another 12 months from {day(end)}.")
        rj = (f"No. {b} gave written notice of non-renewal before the end date of {day(end)}, so the subscription ends and does not renew.")
    add("renewal", p, ch, rj, (f"Does not renew: notice deadline {day(cutoff)} met." if sent <= cutoff else f"Renews for 12 months: notice deadline {day(cutoff)} missed by {(sent - cutoff).days} days."))

# 9. confidentiality survival
def f_survival():
    a, b = two(); yrs = R.choice([2, 3, 5]); term_end = base(); disc = term_end + dt.timedelta(days=R.choice([200, 400, 700, 1300, 2000]))
    until = term_end.replace(year=term_end.year + yrs)
    p = v("survival",
        f"The confidentiality obligations in the agreement between {a} and {b} survive for {yrs} years after the agreement ends. The agreement ended on {day(term_end)}. On {day(disc)}, {b} disclosed {a}'s confidential pricing to a competitor. Was this a breach of confidentiality?",
        f"Post-termination confidentiality. Survival clause: confidentiality continues for {yrs} years after expiry or termination. Agreement terminated {day(term_end)}. Former partner {b} shared {a}'s pricing model with a rival on {day(disc)}. Breach?",
        f"Our old reseller {b} leaked our price list to a competitor on {day(disc)}. The reseller agreement with us ({a}) ended {day(term_end)} and says the confidentiality duties last {yrs} years after it ends. Do we have a claim under the agreement?",
        f"Check whether the confidentiality duty was still running. End of agreement: {day(term_end)}. Survival period: {yrs} years. Disclosure of {a}'s confidential pricing by {b}: {day(disc)}.")
    if disc <= until:
        ch = (f"Yes. The duty survives until {day(until)}. The disclosure on {day(disc)} falls inside that period, so {b} breached its confidentiality obligation.")
        rj = (f"No. The agreement had already ended on {day(term_end)}, so {b} was no longer bound by its terms when it made the disclosure.")
    else:
        ch = (f"No. The duty survived only until {day(until)}. The disclosure on {day(disc)} came after it expired, so it is not a breach of this agreement.")
        rj = (f"Yes. Confidential pricing must never be disclosed, so {b} breached its confidentiality obligation regardless of timing.")
    add("survival", p, ch, rj, (f"Breach: duty survives until {day(until)}." if disc <= until else f"No breach of this agreement: duty expired {day(until)}."))

# 10. force majeure excusing part of a delay
def f_force():
    a, b = two(); due = base(); fm = R.choice([5, 8, 12]); late = fm + R.choice([-2, 3, 6]); c = R.choice(CUR); per = R.choice([500, 1000, 2500])
    arr = due + dt.timedelta(days=late); charge = max(0, late - fm)
    p = v("force",
        f"{a} must complete installation for {b} by {day(due)}, with delay damages of {m(c, per)} per day. Delay caused by a force majeure event extends the completion date day for day. A port strike, accepted as force majeure, delayed the works by {fm} days. Installation was completed on {day(arr)}. What delay damages, if any, are due?",
        f"Construction delay. Completion date: {day(due)}. Delay damages: {m(c, per)}/day. Extension of time: day for day for force majeure. Agreed force majeure event (flooding at site): {fm} days. Actual completion: {day(arr)}. Calculate delay damages payable by {a}.",
        f"{b} is claiming delay damages of {m(c, per)} a day from us ({a}) because we finished on {day(arr)} instead of {day(due)}. Both sides accept that a {fm}-day supplier shutdown was force majeure, and the contract extends the completion date day for day for such events. What do we owe?",
        f"Delay damages after an extension. Contractor {a}; employer {b}. Original completion {day(due)}; finished {day(arr)}; force majeure delay {fm} days (time extended day for day); rate {m(c, per)} per day.")
    if charge:
        ch = (f"Completion was {late} days after the original date, but the {fm}-day force majeure extension moves the date to "
              f"{day(due + dt.timedelta(days=fm))}. Only {charge} days are culpable delay: {charge} x {m(c, per)} = {m(c, charge * per)}.")
    else:
        ch = (f"The {fm}-day force majeure extension moves the completion date to {day(due + dt.timedelta(days=fm))}. Completion on {day(arr)} was "
              f"within the extended date, so no delay damages are due.")
    rj = (f"Installation was {late} days late, so delay damages are {late} x {m(c, per)} = {m(c, late * per)}; force majeure only suspends obligations "
          f"while the event is continuing and does not reduce damages.")
    add("force", p, ch, rj, (f"Damages {m(c, charge * per)} ({charge} culpable days after {fm}-day extension)." if charge else f"No damages: completed within {fm}-day extended date {day(due + dt.timedelta(days=fm))}."))

FAMS = [f_minimum, f_ld, f_notice, f_sla, f_interest, f_precedence, f_cure, f_renewal, f_survival, f_force]
for f in FAMS:
    for _ in range(4): f()

out = sys.argv[1]
with open(out, "w") as fh:
    for r in rows:
        r = {k: v for k, v in r.items() if not k.startswith("_")}
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "rows ->", out)

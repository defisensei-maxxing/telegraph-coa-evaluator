import json, random, datetime as dt, statistics, sys, os
OUTDIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    h, r = divmod(n, 100)
    return ONES[h] + " hundred" + ("" if r == 0 else " and " + words(r))
def w(n): return f"{words(n)} ({n})"
def gbp(x): return f"£{x:,}"
def fmt(d): return f"{d.strftime('%A')} {d.day} {d.strftime('%B %Y')}"
def short(d): return f"{d.strftime('%a')} {d.day} {d.strftime('%b')}"
def pick(r, xs): return r.choice(xs)
def other(r, xs, v): return r.choice([x for x in xs if x != v])
def sub_months(d, m):
    y, mo = d.year, d.month - m
    while mo <= 0: mo += 12; y -= 1
    import calendar
    return dt.date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))
def rand_date(r, weekday=False):
    while True:
        d = dt.date(2026, 1, 1) + dt.timedelta(days=r.randrange(0, 700))
        if not weekday or d.weekday() < 5: return d

TASK = ("Task: Audit this clause. List each obligation or right, the party it binds, "
        "the required action, and every deadline, condition, threshold or exception.")

# Each family returns: clause, task, items(list), notes(list of correct notes), errors(list of (name, items, rationale|None))
def rep(items, i, s): x = list(items); x[i] = s; return x
def drop(items, i): x = list(items); del x[i]; return x
def add(items, s): return list(items) + [s]

# ---------------- TRAIN FAMILIES ----------------
def f_payment(r):
    A, B = pick(r, [("Supplier","Customer"),("Vendor","Client"),("Consultant","Company"),("Agency","Brand")])
    N = pick(r, [14,21,30,45,60]); N2 = other(r, [14,21,30,45,60], N); rt = pick(r, ["1","1.5","2","4"])
    c = f"{B} shall pay each invoice within {w(N)} days of the invoice date. Late payments shall bear interest at {rt}% per month from the due date until the date of payment."
    it = [f"{B} (obligation): pay each invoice within {N} days of the invoice date.",
          f"{B} (obligation on late payment): pay interest at {rt}% per month, running from the due date until payment."]
    return c, None, it, [f"Note: the {N}-day period runs from the invoice date, not from receipt."], [
        ("clock", rep(it,0,f"{B} (obligation): pay each invoice within {N} days of receiving it."), f"Note: the {N}-day period starts only when {B} actually receives the invoice, so a late-delivered invoice extends the deadline."),
        ("interest_start", rep(it,1,f"{B} (obligation on late payment): pay interest at {rt}% per month, running from the invoice date until payment."), "Note: interest therefore accrues on a late invoice from the day it is issued."),
        ("rate_unit", rep(it,1,f"{B} (obligation on late payment): pay interest at {rt}% per year, running from the due date until payment."), f"Note: at {rt}% a year the late-payment cost to {B} is modest."),
        ("number", rep(it,0,f"{B} (obligation): pay each invoice within {N2} days of the invoice date."), f"Note: {B} has {N2} days in total before an invoice becomes overdue."),
    ]

def f_cure(r):
    N = pick(r, [10,14,21,30,60]); A, B = pick(r, [("Supplier","Customer"),("Licensor","Licensee"),("Contractor","Employer")])
    c = f"If either party commits a material breach of this Agreement, the other party may terminate this Agreement by written notice if the breach, where capable of remedy, is not remedied within {w(N)} days after receipt of written notice requiring it to be remedied."
    it = ["Either party (right): may terminate by written notice if the other party commits a material breach.",
          f"Condition: where the breach can be remedied, the breaching party must first receive written notice requiring remedy and then fail to remedy it within {N} days of receiving that notice.",
          "Scope: only material breaches qualify."]
    return c, None, it, ["Note: a material breach that cannot be remedied allows termination without waiting for the cure period."], [
        ("immediate", rep(it,1,"Timing: the non-breaching party may terminate immediately on written notice; no cure period applies."), "Note: this gives the non-breaching party an immediate exit as soon as the breach occurs."),
        ("clock", rep(it,1,f"Condition: where the breach can be remedied, the breaching party must fail to remedy it within {N} days of the breach occurring."), f"Note: the {N} days start on the date of the breach, whether or not notice has been given."),
        ("party", rep(it,0,f"{B} (right): may terminate by written notice if {A} commits a material breach."), f"Note: {A} has no equivalent termination right under this clause."),
        ("scope", rep(it,2,"Scope: any breach qualifies, however minor."), "Note: even a minor breach can therefore lead to termination once the cure period expires."),
        ("modal", rep(it,0,"Either party (obligation): must terminate by written notice if the other party commits a material breach."), "Note: the non-breaching party cannot choose to keep the Agreement alive once the cure period expires."),
    ]

def bdays_after(d, n):
    out = []; x = d
    while len(out) < n:
        x += dt.timedelta(days=1)
        if x.weekday() < 5: out.append(x)
    return out

def f_bizdays(r):
    A, B = pick(r, [("Seller","Buyer"),("Supplier","Customer"),("Manufacturer","Distributor")])
    act, trig, noun = pick(r, [("deliver the Goods","receipt of a Purchase Order","Purchase Order"),
                               ("dispatch replacement parts","receipt of a defect notice","defect notice"),
                               ("provide a written quotation","receipt of a change request","change request")])
    N = r.randint(3, 10); d = rand_date(r, True)
    c = f"{A} shall {act} within {w(N)} Business Days after {trig}. 'Business Day' means any day other than a Saturday, Sunday or public holiday in England."
    t = f"Task: {A} receives the {noun} on {fmt(d)} (no public holidays in the period). State {A}'s obligation and the latest date for performance."
    bd = bdays_after(d, N)
    it = [f"{A} (obligation): {act} within {N} Business Days after {trig}.",
          f"Counting from {fmt(d)}, excluding weekends: {', '.join(short(x) for x in bd)}.",
          f"Latest date: {fmt(bd[-1])}."]
    errs = []
    cal = [d + dt.timedelta(days=i) for i in range(1, N+1)]
    if cal[-1] != bd[-1]:
        errs.append(("calendar", rep(rep(it,1,f"Counting from {fmt(d)}: {', '.join(short(x) for x in cal)}."),2,f"Latest date: {fmt(cal[-1])}."), f"Note: for a short period like {N} days, every calendar day counts."))
    inc = [d] + bdays_after(d, N-1) if d.weekday() < 5 else None
    if inc and inc[-1] != bd[-1]:
        errs.append(("start_day", rep(rep(it,1,f"Counting the day of receipt as day 1: {', '.join(short(x) for x in inc)}."),2,f"Latest date: {fmt(inc[-1])}."), None))
    return c, t, it, [], errs

def f_renewal(r):
    M = pick(r, [30,60,90,120,180]); term = pick(r, ["one-year","two-year","three-year"]); term2 = other(r, ["one-year","two-year","three-year"], term)
    end = rand_date(r); last = end - dt.timedelta(days=M)
    c = f"This Agreement shall automatically renew for successive {term} terms unless either party gives written notice of non-renewal at least {w(M)} days before the end of the then-current term."
    t = f"Task: The current term ends on {fmt(end)}. State the obligation and the last date to serve non-renewal notice."
    it = [f"Either party (right to prevent renewal): serve written notice of non-renewal at least {M} days before the current term ends; otherwise the Agreement renews for a further {term} term.",
          f"Counting back {M} days from {fmt(end)} gives {fmt(last)}.",
          f"Last date: {fmt(last)}."]
    errs = [("renewal_term", rep(it,0,it[0].replace(f"further {term} term", f"further {term2} term")), None),
            ("any_time", rep(rep(it,1,"Notice can be served at any point before the current term ends, as long as it is in writing."),2,f"Last date: {fmt(end)}."), f"Note: the {M}-day figure describes how long the notice runs, not when it must be served.")]
    ml = sub_months(end, M // 30)
    if ml != last:
        errs.append(("months", rep(rep(it,1,f"{M} days is about {M//30} months, so counting back {M//30} months from {fmt(end)} gives {fmt(ml)}."),2,f"Last date: {fmt(ml)}."), None))
    return c, t, it, ["Note: serving a few days early avoids any argument about how the days are counted."], errs

def f_cap(r):
    X = pick(r, [50000,100000,250000,500000,1000000]); Y = pick(r, [30000,75000,120000,180000,400000,750000,1500000])
    if X == Y: Y += 25000
    mode = pick(r, ["greater","lesser"]); ans = max(X,Y) if mode=="greater" else min(X,Y); wrong = min(X,Y) if mode=="greater" else max(X,Y)
    c = f"Each party's total aggregate liability arising out of or in connection with this Agreement shall not exceed the {mode} of (a) {gbp(X)} and (b) the Fees paid in the twelve (12) months preceding the event giving rise to the claim."
    t = f"Task: Fees paid in the 12 months before the relevant event were {gbp(Y)}. State the limitation and the cap that applies."
    it = [f"Limitation (both parties): total aggregate liability is capped at the {mode} of {gbp(X)} and the Fees paid in the 12 months before the event giving rise to the claim.",
          f"Here: the {mode} of {gbp(X)} and {gbp(Y)} is {gbp(ans)}.",
          f"Applicable cap: {gbp(ans)} per party, in aggregate."]
    om = "lesser" if mode=="greater" else "greater"
    return c, t, it, [], [
        ("mode", rep(rep(it,1,f"Here: {gbp(X)} and {gbp(Y)} are compared and the {om} figure, {gbp(wrong)}, sets the limit."),2,f"Applicable cap: {gbp(wrong)} per party, in aggregate."), None),
        ("per_claim", rep(rep(it,0,it[0].replace("total aggregate liability is capped","liability is capped per claim")),2,f"Applicable cap: {gbp(ans)} for each separate claim."), "Note: several claims can each recover up to the cap."),
        ("one_sided", rep(it,0,it[0].replace("(both parties)","(Supplier only)")), "Note: the other party's liability is not limited by this clause."),
    ]

def f_efforts(r):
    A = pick(r, ["Licensee","Distributor","Contractor","Publisher"])
    stds = ["reasonable endeavours","commercially reasonable efforts","all reasonable endeavours","best endeavours"]; s = pick(r, stds); s2 = other(r, stds, s)
    act = pick(r, ["launch the Product in the Territory","obtain the required regulatory approval","complete the data migration","open three retail outlets in the Territory"])
    d = fmt(rand_date(r)).split(" ",1)[1]
    c = f"{A} shall use {s} to {act} by {d}."
    it = [f"{A} (qualified obligation): use {s} to {act} by {d}.", f"Standard: this is an efforts obligation ({s}), not a guarantee of the result."]
    return c, None, it, ["Note: missing the date is not automatically a breach; the question is whether the required efforts were made."], [
        ("absolute", [f"{A} (obligation): {act} by {d}.", "Standard: this is a firm commitment to achieve the result."], f"Note: if the result is not achieved by {d}, {A} is in breach whatever efforts it made."),
        ("standard", [x.replace(s, s2) for x in it], f"Note: the {s2} standard sets how far {A} must go to achieve the result."),
    ]

def f_conf(r):
    N = pick(r, [2,3,5,7,10]); N2 = other(r, [2,3,5,7,10], N); base = pick(r, ["the date of disclosure","termination of this Agreement"]); b2 = "termination of this Agreement" if base=="the date of disclosure" else "the date of disclosure"
    c = f"Recipient shall keep all Confidential Information confidential for {w(N)} years after {base}, except information that (a) is or becomes public other than through Recipient's breach, or (b) was lawfully known to Recipient before disclosure."
    it = [f"Recipient (obligation): keep Confidential Information confidential for {N} years after {base}.",
          "Exception (a): information that is or becomes public, other than through Recipient's breach.",
          "Exception (b): information Recipient lawfully knew before disclosure."]
    return c, None, it, [], [
        ("clock", rep(it,0,f"Recipient (obligation): keep Confidential Information confidential for {N} years after {b2}."), None),
        ("omit_b", drop(it,2), "Note: public information is the only category excluded from the duty."),
        ("qualifier", rep(it,1,"Exception (a): information that is or becomes public, however that happens."), "Note: once information is public, Recipient may use it even if Recipient's own breach made it public."),
        ("number", rep(it,0,f"Recipient (obligation): keep Confidential Information confidential for {N2} years after {base}."), None),
    ]

CONDS = [("promptly notifies {A} in writing of the claim","promptly notify {A} in writing of the claim"),
         ("gives {A} sole control of the defence and settlement","give {A} sole control of the defence and settlement"),
         ("provides reasonable assistance at {A}'s cost","provide reasonable assistance at {A}'s cost"),
         ("makes no admission of liability without {A}'s consent","make no admission of liability without {A}'s consent")]
def f_indem(r):
    A, B = pick(r, [("Supplier","Buyer"),("Licensor","Licensee"),("Contractor","Employer"),("Processor","Controller")])
    subj = pick(r, ["third-party claims that the Products infringe any intellectual property right",
                    f"third-party claims for death or personal injury caused by {A}'s negligence",
                    f"losses arising from {A}'s breach of applicable data protection law"])
    cs = r.sample(CONDS, r.randint(2,3)); L = "abc"
    c = f"{A} shall indemnify {B} against {subj}, provided that {B} " + ", ".join(x[0].format(A=A) for x in cs[:-1]) + " and " + cs[-1][0].format(A=A) + "."
    condline = lambda cc: f"{B} (conditions): to rely on the indemnity, {B} must " + "; ".join(f"({L[i]}) {x[1].format(A=A)}" for i, x in enumerate(cc)) + "."
    it = [f"{A} (obligation): indemnify {B} against {subj}.", condline(cs)]
    k = r.randrange(len(cs))
    return c, None, it, [f"Risk: if {B} fails a condition, it may lose the protection of the indemnity."], [
        ("drop_condition", rep(it,1,condline(cs[:k]+cs[k+1:])), "Note: these are the only conditions on the indemnity."),
        ("party", rep(it,0,f"{B} (obligation): indemnify {A} against {subj}."), None),
        ("invented_cap", add(it, f"Cap: {A}'s liability under this indemnity is limited to the Fees paid in the previous 12 months."), None),
    ]

def f_insure(r):
    A, B = pick(r, [("Tenant","Landlord"),("Contractor","Employer"),("Supplier","Customer")])
    cov = pick(r, ["public liability insurance","professional indemnity insurance","employer's liability insurance"])
    amts = [1000000,2000000,5000000,10000000]; a = pick(r, amts); a2 = other(r, amts, a); N = pick(r, [7,10,14,21,30])
    c = f"{A} shall maintain {cov} with a limit of not less than {gbp(a)} per claim during the Term and shall provide {B} with a copy of the certificate of insurance within {w(N)} days of {B}'s written request."
    it = [f"{A} (ongoing obligation): maintain {cov} with a limit of at least {gbp(a)} per claim throughout the Term.",
          f"{A} (obligation on request): give {B} a copy of the insurance certificate within {N} days of {B}'s written request."]
    return c, None, it, [f"Note: a policy with a lower per-claim limit breaches the first obligation even if cover exists."], [
        ("omit", drop(it,1), f"Note: {A} must keep the cover in place for the whole Term with an insurer of good standing."),
        ("amount", rep(it,0,it[0].replace(gbp(a), gbp(a2))), None),
        ("aggregate", rep(it,0,it[0].replace("per claim","in aggregate across all claims")), None),
        ("trigger", rep(it,1,f"{A} (obligation): give {B} a copy of the insurance certificate every year, within {N} days of each policy renewal."), "Note: no request from the other party is needed."),
    ]

def f_lds(r):
    A, B = pick(r, [("Contractor","Employer"),("Supplier","Customer"),("Developer","Client")])
    d = fmt(rand_date(r)).split(" ",1)[1]; amt = gbp(pick(r,[250,500,1000,2500,5000])); unit = pick(r, ["day","week"]); u2 = "week" if unit=="day" else "day"; cap = pick(r,[5,10,15,20])
    c = f"{A} shall achieve Completion by {d}. If Completion is delayed, {A} shall pay {B} liquidated damages of {amt} per {unit} of delay, up to a maximum of {cap}% of the Contract Price."
    it = [f"{A} (obligation): achieve Completion by {d}.", f"{A} (obligation on delay): pay {B} liquidated damages of {amt} per {unit} of delay.", f"Cap: total liquidated damages are limited to {cap}% of the Contract Price."]
    return c, None, it, [], [
        ("invented_termination", add(it, f"{B} (right): may also terminate the Agreement immediately for any delay past {d}."), None),
        ("cap_removed", rep(it,2,f"Cap: liquidated damages keep accruing at {amt} per {unit} for the whole period of delay, without limit."), None),
        ("unit", rep(it,1,it[1].replace(f"per {unit}", f"per {u2}")), None),
        ("invented_exclusive", add(it, f"Exclusivity: liquidated damages are {B}'s sole and exclusive remedy for delay."), None),
    ]

def f_consent(r):
    A, B = pick(r, [("Licensee","Licensor"),("Contractor","Customer"),("Tenant","Landlord"),("Distributor","Supplier")])
    act = pick(r, ["sub-license any of its rights","subcontract any of the Services","make any public announcement about this Agreement","relocate the Equipment from the Site"])
    rs = r.random() < 0.5
    c = f"{A} shall not {act} without {B}'s prior written consent" + (", such consent not to be unreasonably withheld or delayed" if rs else "") + "."
    it = [f"{A} (restriction): must not {act} without {B}'s prior written consent.",
          f"{B} (obligation): must not unreasonably withhold or delay consent." if rs else f"{B}: the clause sets no standard for consent, so on this text {B} may refuse at its discretion."]
    flip = (f"{B}: may refuse consent at its absolute discretion.", f"Note: {B} does not need to give reasons for a refusal.") if rs else (f"{B} (obligation): must not unreasonably withhold or delay consent.", "Note: a refusal without good reason would breach the clause.")
    return c, None, it, [], [
        ("standard", rep(it,1,flip[0]), flip[1]),
        ("form", rep(it,0,f"{A} (restriction): must not {act} without {B}'s prior consent, which may be given orally or in writing."), None),
    ]

SECTIONS = [(4,"Payment"),(7,"Confidentiality"),(9,"Indemnity"),(11,"Limitation of Liability"),(12,"Data Protection"),(14,"Intellectual Property"),(16,"Audit")]
def f_survival(r):
    ss = sorted(r.sample(SECTIONS, r.randint(2,3))); N = pick(r,[1,2,3,5,6]); N2 = other(r,[1,2,3,5,6],N)
    extra = r.choice([s for s in SECTIONS if s not in ss])
    names = " and ".join(f"{n} ({t})" for n, t in ss) if len(ss)==2 else f"{ss[0][0]} ({ss[0][1]}), {ss[1][0]} ({ss[1][1]}) and {ss[2][0]} ({ss[2][1]})"
    c = f"Sections {names} shall survive termination or expiry of this Agreement for a period of {w(N)} years."
    yrs = lambda n: "1 year" if n == 1 else f"{n} years"
    it = [f"Section {n} ({t}): survives termination or expiry for {yrs(N)}." for n, t in ss] + ["Other sections do not survive by virtue of this clause."]
    k = r.randrange(len(ss)); n, t = ss[k]
    return c, None, it, [], [
        ("indefinite", rep(it,k,f"Section {n} ({t}): survives termination or expiry indefinitely, as obligations of this kind are not time-limited."), None),
        ("number", rep(it,k,f"Section {n} ({t}): survives termination or expiry for {yrs(N2)}."), None),
        ("extra", it[:-1] + [f"Section {extra[0]} ({extra[1]}): also survives for {yrs(N)}, as it is closely connected to the sections listed."] + it[-1:], None),
    ]

def f_notice(r):
    ms = r.sample(["by hand","by recorded delivery","by pre-paid first-class post","by courier"], 2)
    addr = pick(r, ["registered office","address set out at the top of this Agreement"]); ev = pick(r, ["termination","breach","non-renewal"]); em = r.random() < 0.5
    tail = "; notice by email shall not be valid." if em else ", or by email provided that a copy is also sent by one of those methods within two (2) Business Days."
    c = f"Any notice of {ev} must be given in writing and delivered {ms[0]} or {ms[1]} to the {addr} of the receiving party{tail}"
    it = [f"Party giving notice (requirement): a notice of {ev} must be in writing and delivered {ms[0]} or {ms[1]} to the receiving party's {addr}.",
          "Email: not valid, even if received." if em else "Email: valid only if a copy is also sent by one of those methods within 2 Business Days."]
    e2 = ("Email: email alone is not enough, but email with a read receipt or written acknowledgement is acceptable." if em else "Email: an email notice is valid on its own; the follow-up copy is optional good practice.")
    return c, None, it, [f"Risk: a notice of {ev} that does not follow this procedure may be ineffective."], [
        ("email", rep(it,1,e2), None),
        ("method", rep(it,0,f"Party giving notice (requirement): a notice of {ev} must be in writing and delivered {ms[0]} to the receiving party's {addr}; no other delivery method is valid."), None),
    ]

def f_cp(r):
    A, B = pick(r, [("Seller","Buyer"),("Developer","Investor"),("Contractor","Employer")])
    amt = gbp(pick(r,[50000,100000,250000,400000,1000000])); inst = pick(r,["Second Instalment","Deferred Consideration","Milestone Payment"])
    dl = pick(r, ["the audited accounts for FY2025","the signed landlord consent","the building control completion certificate","evidence that the key licences have been transferred"])
    N = pick(r,[5,10,15,20])
    c = f"{B}'s obligation to pay the {inst} of {amt} is conditional upon {A} delivering {dl} to {B}. {B} shall pay the {inst} within {w(N)} Business Days after such delivery."
    it = [f"{A} (condition precedent): deliver {dl} to {B}.", f"{B} (conditional obligation): pay the {inst} of {amt} within {N} Business Days after that delivery."]
    return c, None, it, [f"Note: until delivery, {B} owes nothing and the {N}-day clock does not start."], [
        ("clock", rep(it,1,f"{B} (obligation): pay the {inst} of {amt} within {N} Business Days after signing."), f"Note: the two obligations are independent; late delivery by {A} does not delay payment."),
        ("independent", [f"{A} (obligation): deliver {dl} to {B}.", it[1]] + [f"Note: if {A} delivers late, {B}'s remedy is a damages claim, not withholding the {inst}."], None),
    ]

def f_audit(r):
    A, B = pick(r, [("Supplier","Customer"),("Licensee","Licensor"),("Contractor","Client")])
    nd = pick(r,[10,14,30]); fr = pick(r,[6,12,24]); th = pick(r,[3,5,10]); th2 = other(r,[3,5,10],th); fr2 = other(r,[6,12,24],fr)
    c = f"{A} shall permit {B}, on not less than {w(nd)} days' written notice, to audit {A}'s records relating to the Fees no more than once in any {w(fr)} month period. {B} shall bear the cost of the audit unless it reveals an overcharge exceeding {th}%, in which case {A} shall reimburse the reasonable audit costs."
    it = [f"{A} (obligation): allow {B} to audit its Fee-related records.", f"Limits: at least {nd} days' written notice; no more than once in any {fr} months.",
          f"{B} (default): bears the audit cost.", f"{A} (conditional obligation): reimburses reasonable audit costs only if the audit reveals an overcharge exceeding {th}%."]
    return c, None, it, [], [
        ("threshold", rep(it,3,f"{A} (conditional obligation): reimburses reasonable audit costs if the audit reveals any overcharge at all."), None),
        ("threshold_num", rep(it,3,it[3].replace(f"{th}%", f"{th2}%")), None),
        ("frequency", rep(it,1,f"Limits: at least {nd} days' written notice; no more than once in any {fr2} months."), None),
        ("cost", rep(rep(it,2,f"{A} (obligation): bears the cost of every audit."),3,f"{A} (additional obligation): also refunds any overcharge exceeding {th}%."), None),
    ]

def f_delete(r):
    N = pick(r,[14,30,60,90]); N2 = other(r,[14,30,60,90],N); trig = pick(r,["the end of the Services","termination or expiry of this Agreement"])
    c = f"Processor shall delete all Personal Data within {w(N)} days after {trig} and, on Controller's written request, certify the deletion in writing, unless retention is required by applicable law, in which case Processor shall inform Controller of that requirement."
    it = [f"Processor (obligation): delete all Personal Data within {N} days after {trig}.", "Processor (obligation on request): certify the deletion in writing if Controller asks in writing.",
          "Exception: Processor may retain data only where applicable law requires it.", "Processor (obligation if exception used): inform Controller of that legal requirement."]
    return c, None, it, [], [
        ("omit_inform", drop(it,3), "Note: Processor can rely on the legal-retention exception without telling Controller."),
        ("invented_exception", rep(it,2,"Exception: Processor may retain data where applicable law requires it or where it has a legitimate business need, at its discretion."), None),
        ("trigger", rep(it,1,"Processor (obligation): certify the deletion in writing to Controller automatically, whether or not Controller asks."), None),
        ("number", rep(it,0,it[0].replace(f"within {N} days", f"within {N2} days")), None),
    ]

def f_setoff(r):
    A, B = pick(r, [("Supplier","Customer"),("Licensor","Licensee"),("Landlord","Tenant"),("Lender","Borrower")])
    c = f"{B} shall pay all amounts due under this Agreement in full without any set-off, counterclaim, deduction or withholding, except any deduction or withholding required by law."
    it = [f"{B} (obligation): pay all amounts due in full.", "Prohibition: no set-off, counterclaim, deduction or withholding.", "Exception: only deductions or withholdings required by law."]
    return c, None, it, [f"Risk: {B} cannot net off its own claims against {A} from payments."], [
        ("setoff_allowed", rep(it,1,f"{B} (right): may set off amounts it reasonably believes {A} owes it, provided it gives {A} written notice."), None),
        ("dispute", rep(it,2,"Exception: deductions required by law, and amounts disputed in good faith pending resolution."), None),
    ]

def f_assign(r):
    c = "Neither party may assign this Agreement without the other's prior written consent, except that either party may assign it without consent to an Affiliate or to a successor in a merger or sale of substantially all of its assets, on written notice to the other party."
    it = ["Both parties (restriction): no assignment without the other party's prior written consent.",
          "Exception: either party may assign without consent to (a) an Affiliate or (b) a successor in a merger or sale of substantially all its assets.",
          "Assigning party (obligation under the exception): give the other party written notice."]
    v = pick(r, [0, 14, 30, 60])
    if v:
        c = c.replace("on written notice to the other party.", f"on not less than {w(v)} days' prior written notice to the other party.")
        it[2] = f"Assigning party (obligation under the exception): give the other party at least {v} days' prior written notice."
    return c, None, it, [], [
        ("omit_notice", rep(it,2,"Under the exception no further step is needed; the assignment takes effect immediately."), None),
        ("affiliate", rep(it,1,"Exception: either party may assign without consent to a successor in a merger or sale of substantially all its assets; assignment to an Affiliate still needs consent."), None),
        ("invented_coc", add(it, "Other party (right): may terminate within 60 days of an assignment to a successor following a change of control."), None),
    ]

def f_warranty(r):
    A, B = pick(r, [("Vendor","Customer"),("Supplier","Buyer"),("Developer","Client")])
    N = pick(r,[30,60,90,180]); st = pick(r,["Delivery","Acceptance"]); st2 = "Acceptance" if st=="Delivery" else "Delivery"
    obj = pick(r, ["the Software will perform materially in accordance with the Documentation","the Goods will be free from material defects in materials and workmanship"])
    c = f"{A} warrants that {obj} for {w(N)} days from {st}. {B}'s sole remedy for breach of this warranty is for {A}, at {A}'s option, to repair or replace the affected item or refund the price paid for it."
    it = [f"{A} (warranty): {obj.replace('will ','')} for {N} days from {st}.", f"Remedy: repair, replace or refund, with {A} choosing which.", f"Exclusivity: this is {B}'s sole remedy for breach of the warranty."]
    it[0] = f"{A} (warranty): {obj} for {N} days from {st}."
    return c, None, it, [], [
        ("option", rep(it,1,f"Remedy: repair, replace or refund, with {B} choosing which."), None),
        ("start", rep(it,0,it[0].replace(f"from {st}", f"from {st2}")), None),
        ("not_exclusive", rep(it,2,f"Exclusivity: {B} may also claim damages for any loss caused by the defect, in addition to these remedies."), None),
    ]

def f_nonsolicit(r):
    M = pick(r,[6,9,12,18,24]); M2 = other(r,[6,9,12,18,24],M); mutual = r.random() < 0.6
    A, B = pick(r, [("Contractor","Client"),("Supplier","Customer"),("Agency","Brand")])
    who = "neither party shall" if mutual else f"{A} shall not"; obj = "the other party" if mutual else B
    c = f"During the Term and for {w(M)} months thereafter, {who} solicit for employment any employee of {obj} who was directly involved in the Services, provided that general advertisements not targeted at such employees shall not breach this clause."
    it = [("Both parties" if mutual else A) + f" (restriction): must not solicit for employment {'the other party' if mutual else B}'s employees who were directly involved in the Services.",
          f"Duration: the Term plus {M} months after it ends.", "Exception: general advertisements not targeted at those employees are not a breach."]
    sc = f"{A} (restriction): must not solicit for employment {B}'s employees who were directly involved in the Services." if mutual else f"Both parties (restriction): must not solicit for employment the other party's employees who were directly involved in the Services."
    return c, None, it, [], [
        ("scope", rep(it,0,sc), None),
        ("number", rep(it,1,f"Duration: the Term plus {M2} months after it ends."), None),
        ("omit_carveout", rep(it,2,"Exception: none. Any approach that leads to hiring a covered employee breaches the clause, including through public job advertisements."), None),
    ]

def f_incident(r):
    A, B = pick(r, [("Provider","Customer"),("Processor","Controller"),("Vendor","Client")]); H = pick(r,[24,36,48,72]); H2 = other(r,[24,36,48,72],H)
    c = f"{A} shall notify {B} of a Security Incident without undue delay, and in any event no later than {w(H)} hours after becoming aware of it."
    it = [f"{A} (obligation): notify {B} of a Security Incident without undue delay.", f"Outer limit: no later than {H} hours after {A} becomes aware of the incident."]
    return c, None, it, [f"Note: the clock starts on awareness, not occurrence, and \"without undue delay\" can require notice well before {H} hours."], [
        ("clock", rep(it,1,f"Outer limit: no later than {H} hours after the Security Incident occurs."), "Note: the clock starts when the incident happens, even if it is discovered later."),
        ("number", rep(it,1,it[1].replace(f"{H} hours", f"{H2} hours")), None),
        ("omit_undue", [f"{A} (obligation): notify {B} of a Security Incident within {H} hours after becoming aware of it."], f"Note: {A} may use the full {H} hours before notifying."),
    ]

def f_price(r):
    A, B = pick(r, [("Supplier","Customer"),("Provider","Client"),("Licensor","Licensee")]); p = pick(r,[3,5,7,10]); p2 = other(r,[3,5,7,10],p); N = pick(r,[30,60,90])
    c = f"{A} may increase the Fees once in each Contract Year by no more than {p}% on at least {w(N)} days' written notice to {B}."
    it = [f"{A} (right): may increase the Fees.", f"Limits: once per Contract Year; by no more than {p}%; on at least {N} days' written notice to {B}."]
    return c, None, it, ["Note: this is a right, not an automatic increase; without notice the Fees stay the same."], [
        ("automatic", rep(it,0,f"Fees (automatic): increase by {p}% at the start of each Contract Year."), f"Note: {B} should budget for the increase every year."),
        ("number", rep(it,1,it[1].replace(f"{p}%", f"{p2}%")), None),
        ("invented_index", add(it, "Basis: any increase must track the Consumer Prices Index for the previous 12 months."), None),
        ("frequency", rep(it,1,f"Limits: as often as {A} chooses; by no more than {p}% each time; on at least {N} days' written notice to {B}."), None),
    ]

def f_exclusive(r):
    A, B = pick(r, [("Supplier","Distributor"),("Manufacturer","Retailer")]); terr = pick(r,["the United Kingdom","Ireland","the EEA","Scotland"]); N = pick(r,[14,21,30])
    c = f"During the Term, {B} shall purchase the Products exclusively from {A} for resale in {terr}, provided that {A} is able to meet {B}'s orders within {w(N)} days of each order."
    it = [f"{B} (obligation): during the Term, buy the Products only from {A} for resale in {terr}.", f"Condition: applies only while {A} can meet {B}'s orders within {N} days of each order."]
    return c, None, it, [f"Note: if {A} cannot fill orders within {N} days, the exclusivity condition is not met."], [
        ("drop_proviso", rep(it,1,f"Condition: none; the exclusivity applies regardless of {A}'s ability to supply."), None),
        ("mutual", add(it, f"{A} (obligation): must not supply the Products to any other reseller in {terr}."), None),
        ("territory", rep(it,0,f"{B} (obligation): during the Term, buy the Products only from {A}, wherever they are resold."), None),
    ]

def f_minpurchase(r):
    A, B = pick(r, [("Supplier","Distributor"),("Licensor","Licensee")]); Q = pick(r,[500,1000,5000,10000]); N = pick(r,[30,60,90])
    c = f"{B} shall purchase at least {Q:,} units in each Contract Year. If {B} fails to do so, {A} may, as its sole remedy, convert {B}'s appointment to a non-exclusive appointment on {w(N)} days' written notice."
    it = [f"{B} (obligation): buy at least {Q:,} units in each Contract Year.", f"{A} (right on shortfall): may convert {B}'s appointment to non-exclusive on {N} days' written notice.", f"Exclusivity of remedy: this is {A}'s sole remedy for the shortfall."]
    return c, None, it, [], [
        ("invented_damages", rep(it,2,f"Additional remedy: {A} may also claim the profit lost on the shortfall units."), None),
        ("invented_termination", add(it, f"{A} (right): may terminate the Agreement if the shortfall happens in two consecutive Contract Years."), None),
        ("modal", rep(it,1,f"{A} (obligation on shortfall): must convert {B}'s appointment to non-exclusive on {N} days' written notice."), None),
    ]

def f_subcon(r):
    A, B = pick(r, [("Contractor","Employer"),("Supplier","Customer"),("Distributor","Supplier")])
    sub = "sub-distributors" if A=="Distributor" else "subcontractors"
    c = f"{A} may engage {sub} with {B}'s prior written consent. {A} shall remain responsible for all acts and omissions of its {sub} as if they were its own."
    it = [f"{A} (right): may engage {sub}, but only with {B}'s prior written consent.", f"{A} (obligation): remains responsible for all acts and omissions of its {sub} as if they were its own."]
    return c, None, it, [], [
        ("liability_shift", rep(it,1,f"{sub.capitalize()} (obligation): are directly responsible to {B} for their own acts and omissions; {A} is responsible only for selecting them carefully."), None),
        ("consent_dropped", rep(it,0,f"{A} (right): may engage {sub} freely, provided it tells {B} in writing."), None),
    ]

def f_fm(r):
    N = pick(r,[3,5,7,10]); M = pick(r,[30,60,90]); M2 = other(r,[30,60,90],M)
    c = f"Neither party shall be liable for any delay in performing its obligations caused by Force Majeure, provided that the affected party notifies the other party within {w(N)} days of the start of the Force Majeure event and uses reasonable endeavours to mitigate its effects. If the Force Majeure event continues for more than {w(M)} days, either party may terminate this Agreement on written notice."
    it = ["Both parties (relief): not liable for delay caused by Force Majeure.", f"Conditions: the affected party must (a) notify the other within {N} days of the event starting and (b) use reasonable endeavours to mitigate.", f"Either party (right): may terminate on written notice if the event continues for more than {M} days."]
    return c, None, it, [], [
        ("drop_condition", rep(it,1,"Conditions: the affected party must use reasonable endeavours to mitigate."), "Note: there is no deadline for telling the other party about the event."),
        ("party", rep(it,2,f"Unaffected party only (right): may terminate on written notice if the event continues for more than {M} days."), None),
        ("number", rep(it,2,it[2].replace(f"{M} days", f"{M2} days")), None),
    ]

def f_ip(r):
    A, B = pick(r, [("Consultant","Client"),("Agency","Brand"),("Developer","Company")])
    c = f"Ownership of all Deliverables shall vest in {B} upon payment in full of the relevant Fees. {A} retains ownership of its Background IP and grants {B} a non-exclusive, perpetual licence to use the Background IP as incorporated in the Deliverables."
    it = [f"{B} (ownership): acquires the Deliverables, but only once the relevant Fees are paid in full.", f"{A} (retained right): keeps ownership of its Background IP.", f"{A} (grant): gives {B} a non-exclusive, perpetual licence to use the Background IP as incorporated in the Deliverables."]
    return c, None, it, [f"Note: until full payment, ownership of the Deliverables stays with {A}."], [
        ("vesting", rep(it,0,f"{B} (ownership): owns the Deliverables from the moment they are created."), None),
        ("exclusive", rep(it,2,it[2].replace("non-exclusive", "exclusive")), None),
        ("scope", rep(it,2,f"{A} (grant): gives {B} a non-exclusive, perpetual licence to use the Background IP for any purpose."), None),
    ]

def f_publicity(r):
    A, B = pick(r, [("Supplier","Customer"),("Agency","Client"),("Provider","Customer")])
    c = f"Neither party shall use the other party's name or logo in any publicity without the other party's prior written consent, except that {A} may list {B} as a customer on its website."
    it = ["Both parties (restriction): no use of the other party's name or logo in publicity without prior written consent.", f"Exception: {A} may list {B} as a customer on its website."]
    return c, None, it, [], [
        ("broaden", rep(it,1,f"Exception: {A} may list {B} as a customer on its website and in case studies and sales presentations."), None),
        ("one_way", rep(it,0,f"{A} (restriction): no use of {B}'s name or logo in publicity without prior written consent."), None),
        ("logo", rep(it,1,f"Exception: {A} may list {B} as a customer on its website, including {B}'s logo."), None),
    ]

def f_keypers(r):
    A, B = pick(r, [("Supplier","Customer"),("Consultant","Client"),("Contractor","Employer")]); N = pick(r,[5,10,15,20])
    c = f"{A} shall not replace any Key Personnel without {B}'s prior written consent, except in the case of death, serious illness or resignation, in which case {A} shall provide a replacement of equivalent skill and experience within {w(N)} Business Days."
    it = [f"{A} (restriction): must not replace Key Personnel without {B}'s prior written consent.", "Exception: death, serious illness or resignation.", f"{A} (obligation if the exception applies): provide a replacement of equivalent skill and experience within {N} Business Days."]
    return c, None, it, [], [
        ("omit", drop(it,2), f"Note: {A} may take whatever time it needs to find a suitable replacement."),
        ("exception", rep(it,1,"Exception: death, serious illness, resignation or reassignment to another client."), None),
        ("days", rep(it,2,it[2].replace("Business Days","calendar days")), None),
    ]

def f_retention(r):
    p = pick(r,[3,5,10]); p2 = other(r,[3,5,10],p); N = pick(r,[30,90,180,365]); A, B = pick(r, [("Contractor","Employer"),("Developer","Client")])
    c = f"{B} may retain {p}% of each interim payment as a retention. {B} shall release the retention to {A} within {w(N)} days after the issue of the Completion Certificate."
    it = [f"{B} (right): may hold back {p}% of each interim payment as a retention.", f"{B} (obligation): release the retention to {A} within {N} days after the Completion Certificate is issued."]
    return c, None, it, [], [
        ("modal", rep(it,0,f"{B} (obligation): must hold back {p}% of each interim payment as a retention."), None),
        ("number", rep(it,0,it[0].replace(f"{p}%", f"{p2}%")), None),
        ("trigger", rep(it,1,f"{B} (obligation): release the retention to {A} within {N} days after final payment of the Contract Price."), None),
    ]

TRAIN = [f_payment,f_cure,f_bizdays,f_renewal,f_cap,f_efforts,f_conf,f_indem,f_insure,f_lds,f_consent,f_survival,f_notice,f_cp,f_audit,
         f_delete,f_setoff,f_assign,f_warranty,f_nonsolicit,f_incident,f_price,f_exclusive,f_minpurchase,f_subcon,f_fm,f_ip,f_publicity,f_keypers,f_retention]

# ---------------- VALIDATION FAMILIES (held out) ----------------
def v_deposit(r):
    N = pick(r,[10,14,30]); N2 = other(r,[10,14,30],N)
    c = f"Landlord shall return the Deposit to Tenant within {w(N)} days after the end of the Tenancy, less the reasonable cost of repairing any damage to the Property beyond fair wear and tear."
    it = [f"Landlord (obligation): return the Deposit within {N} days after the Tenancy ends.", "Deduction: only the reasonable cost of repairing damage beyond fair wear and tear."]
    return c, None, it, [], [
        ("fwt", rep(it,1,"Deduction: the cost of any repairs or redecoration needed to return the Property to its original condition."), "Note: normal ageing and use of the Property can therefore be charged to Tenant."),
        ("number", rep(it,0,it[0].replace(f"{N} days", f"{N2} days")), f"Note: Tenant should expect the balance within {N2} days of moving out."),
        ("trigger", rep(it,0,f"Landlord (obligation): return the Deposit within {N} days after Tenant hands back the keys and an inspection is completed."), None),
    ]

def v_rentreview(r):
    k = pick(r,[2,3,4,5]); k2 = other(r,[1,2,3,4,5],k)
    c = f"The Rent shall be reviewed on every {words(k)}th anniversary of the Term Commencement Date. The reviewed Rent shall be the higher of the Rent payable immediately before the review date and the open market rent at the review date."
    c = c.replace("threeth","third").replace("fiveth","fifth")
    nth = {1:"first",2:"second",3:"third",4:"fourth",5:"fifth"}
    c = c.replace("twoth","second").replace("fourth","fourth")
    it = [f"Rent review: on every {nth[k]} anniversary of the Term Commencement Date.", "Reviewed Rent: the higher of the passing Rent and the open market rent at the review date, so the Rent cannot go down."]
    return c, None, it, [], [
        ("downward", rep(it,1,"Reviewed Rent: the open market rent at the review date, which may be higher or lower than the passing Rent."), "Note: in a falling market, Tenant benefits from a lower Rent after review."),
        ("frequency", rep(it,0,f"Rent review: every year on the anniversary of the Term Commencement Date." if k2==1 else f"Rent review: on every {nth[k2]} anniversary of the Term Commencement Date."), None),
    ]

def v_convenience(r):
    A, B = pick(r, [("Supplier","Customer"),("Consultant","Client")]); N = pick(r,[30,60,90])
    c = f"{B} may terminate this Agreement for convenience on {w(N)} days' written notice to {A}, provided that {B} shall pay {A} for all Services performed up to the termination date."
    it = [f"{B} (right): may terminate for convenience on {N} days' written notice to {A}.", f"{B} (obligation on termination): pay {A} for all Services performed up to the termination date."]
    return c, None, it, [], [
        ("mutual", rep(it,0,f"Either party (right): may terminate for convenience on {N} days' written notice."), f"Note: {A} can also walk away without cause, so {B} has no guaranteed continuity of service."),
        ("omit_payment", drop(it,1), f"Note: {B} can exit without further cost once the notice period ends."),
        ("invented_fee", add(it, f"{B} (obligation): also pay a termination fee equal to one month's Fees."), f"Note: the total exit cost for {B} is the work done plus the fee."),
    ]

def v_sla(r):
    A, B = pick(r, [("Provider","Customer"),("Host","Client")]); x = pick(r,["99.5","99.9","99.95"]); cr = pick(r,[5,10,15])
    c = f"If Availability in any calendar month falls below {x}%, {A} shall credit {B} with {cr}% of the Fees for that month. Service credits are {B}'s sole and exclusive remedy for any failure to meet the Availability target."
    it = [f"{A} (obligation): if monthly Availability is below {x}%, credit {B} with {cr}% of that month's Fees.", f"Exclusivity: service credits are {B}'s sole and exclusive remedy for Availability failures."]
    return c, None, it, [], [
        ("not_exclusive", rep(it,1,f"Remedies: {B} may claim service credits and may also claim damages for losses caused by the outage."), f"Note: credits are a minimum; serious outages can still support a full damages claim by {B}."),
        ("cash", rep(it,0,f"{A} (obligation): if monthly Availability is below {x}%, pay {B} {cr}% of that month's Fees in cash as a refund."), f"Note: {B} can take the refund even if it does not renew."),
        ("threshold", rep(it,0,it[0].replace(f"below {x}%", "below 99%")), "Note: Availability between 99% and the stated target earns no credit."),
    ]

def v_escalation(r):
    N = pick(r,[7,10,14,21])
    c = f"Before commencing court proceedings, the parties shall attempt to resolve any dispute by referring it to their senior executives, who shall meet within {w(N)} days of a written request by either party. Nothing in this clause prevents either party from seeking urgent injunctive relief."
    it = ["Both parties (obligation): before starting court proceedings, refer the dispute to their senior executives.", f"Timing: the executives must meet within {N} days of a written request by either party.", "Exception: either party may seek urgent injunctive relief at any time."]
    return c, None, it, [], [
        ("omit_carveout", drop(it,2), "Note: no court proceedings of any kind may start until the executives have met."),
        ("invented_mediation", add(it, "Next step: if the executives cannot agree, the dispute must go to mediation before court proceedings."), "Note: skipping mediation could let the other party stay any proceedings."),
    ]

def v_records(r):
    A, B = pick(r, [("Supplier","Customer"),("Contractor","Authority")]); N = pick(r,[3,6,7]); M = pick(r,[5,10])
    c = f"{A} shall keep accurate records relating to the Services for {w(N)} years after expiry or termination of this Agreement and shall make them available to {B} on {w(M)} Business Days' notice."
    it = [f"{A} (obligation): keep accurate records relating to the Services for {N} years after expiry or termination.", f"{A} (obligation): make the records available to {B} on {M} Business Days' notice."]
    return c, None, it, [], [
        ("clock", rep(it,0,f"{A} (obligation): keep accurate records relating to the Services for {N} years after each record is created."), f"Note: records older than {N} years can be destroyed even while the Agreement is still running."),
        ("days", rep(it,1,it[1].replace("Business Days","calendar days")), "Note: weekends count towards the notice period.")
    ]

def v_noncompete(r):
    A = pick(r, ["Seller","Consultant","Distributor"]); N = pick(r,[6,12,24]); M = pick(r,[6,12])
    c = f"{A} shall not, during the Term and for {w(N)} months after it ends, supply competing products to any customer in the Territory that {A} supplied during the last {w(M)} months of the Term."
    it = [f"{A} (restriction): must not supply competing products to restricted customers.", f"Restricted customers: customers in the Territory that {A} supplied in the last {M} months of the Term.", f"Duration: the Term plus {N} months."]
    return c, None, it, [], [
        ("scope", rep(it,1,"Restricted customers: any customer in the Territory, whether or not previously supplied."), f"Note: this effectively bars {A} from the Territory's market for the whole period."),
        ("lookback", rep(it,1,f"Restricted customers: customers in the Territory that {A} supplied at any time during the Term."), "Note: a customer served only in the first year of the Term is still covered."),
    ]

def v_change(r):
    A = pick(r, ["Supplier","Contractor"]); N = pick(r,[3,5,10])
    c = f"No change to the Services shall be binding unless agreed in a written Change Note signed by both parties. {A} shall provide a written quotation for any requested change within {w(N)} Business Days of the request."
    it = ["Both parties (requirement): a change to the Services binds only if recorded in a written Change Note signed by both.", f"{A} (obligation): provide a written quotation for any requested change within {N} Business Days."]
    return c, None, it, [], [
        ("email", rep(it,0,"Both parties (requirement): a change to the Services binds once agreed in writing, including by email exchange."), "Note: a signed Change Note is good practice but not essential."),
        ("must_accept", add(it, f"{A} (obligation): must carry out any requested change at the quoted price."), None),
    ]

def v_acceptance(r):
    A, B = pick(r, [("Supplier","Customer"),("Developer","Client")]); N = pick(r,[5,10,14,30])
    c = f"{B} shall carry out the Acceptance Tests within {w(N)} days of delivery of each Deliverable. If {B} does not notify {A} in writing of a failure within that period, the Deliverable shall be deemed accepted."
    it = [f"{B} (obligation): carry out the Acceptance Tests within {N} days of delivery.", f"Deemed acceptance: if {B} does not give written notice of a failure within those {N} days, the Deliverable is accepted."]
    return c, None, it, [], [
        ("silence", rep(it,1,f"Deemed rejection: if {B} does not confirm acceptance in writing within those {N} days, the Deliverable is treated as failed."), f"Note: {A} carries the risk of {B} staying silent."),
        ("clock", rep(it,0,f"{B} (obligation): carry out the Acceptance Tests within {N} days of installation."), "Note: if installation happens later than delivery, the test window moves with it."),
    ]

def v_bribery(r):
    A, B = pick(r, [("Supplier","Customer"),("Agent","Principal")])
    c = f"{A} shall comply with the Bribery Act 2010 and shall promptly report to {B} any request or demand for any undue financial or other advantage received by {A} in connection with this Agreement."
    it = [f"{A} (obligation): comply with the Bribery Act 2010.", f"{A} (obligation): promptly report to {B} any request or demand for an undue advantage received in connection with this Agreement."]
    return c, None, it, [], [
        ("omit_report", drop(it,1), f"Note: {A}'s duty is limited to complying with the Act itself."),
        ("deadline", rep(it,1,f"{A} (obligation): report to {B} within 24 hours any request or demand for an undue advantage received in connection with this Agreement."), "Note: a report on day two would be late."),
    ]

VAL = [v_deposit,v_rentreview,v_convenience,v_sla,v_escalation,v_records,v_noncompete,v_change,v_acceptance,v_bribery]

# ---------------- assembly ----------------
def render(items): return "\n".join(f"{i}. {x}" if not x.startswith(("Note:","Risk:")) else x for i, x in enumerate(items, 1))
def render(items):
    out, n = [], 0
    for x in items:
        if x.startswith(("Note:","Risk:")): out.append(x)
        else: n += 1; out.append(f"{n}. {x}")
    return "\n".join(out)

def build(families, total, seed, longer_target=0.72):
    r = random.Random(seed); rows, seen = [], set()
    per = [total // len(families) + (1 if i < total % len(families) else 0) for i in range(len(families))]
    for fam, q in zip(families, per):
        made, tries, ei = 0, 0, 0
        while made < q and tries < 3000:
            tries += 1
            clause, task, it, notes, errs = fam(r)
            if not errs: continue
            name, bad, why = errs[ei % len(errs)]
            prompt = f"Intent: CONTRACT_OBLIGATION_AUDIT\nContract text: {clause}\n{task or TASK}"
            want_longer = r.random() < longer_target
            ch_items = list(it); rj_items = list(bad)
            if notes and r.random() < (0.2 if want_longer else 0.8): ch_items.append(notes[0])
            if why and (want_longer or r.random() < 0.15): rj_items.append(why)
            ch, rj = render(ch_items), render(rj_items)
            if want_longer and len(rj) <= len(ch) and notes and notes[0] in ch_items:
                ch_items.remove(notes[0]); ch = render(ch_items)
            if want_longer != (len(rj) > len(ch)) and r.random() < 0.85: continue
            key = (prompt, rj)
            if key in seen or ch == rj: continue
            seen.add(key); rows.append({"prompt": prompt, "chosen": ch, "rejected": rj, "_err": f"{fam.__name__}:{name}"}); made += 1; ei += 1
    r.shuffle(rows)
    return rows

def stats(rows, label):
    lg = sum(len(x["rejected"]) > len(x["chosen"]) for x in rows)
    ratios = [len(x["rejected"]) / len(x["chosen"]) for x in rows]
    errs = len(set(x["_err"] for x in rows)); prompts = len(set(x["prompt"] for x in rows))
    print(f"{label}: {len(rows)} pairs | rejected longer {lg} ({lg/len(rows):.0%}) | rej/chosen len median {statistics.median(ratios):.2f} | unique prompts {prompts} | family:error combos {errs} | max chars {max(len(x['prompt'])+len(x['rejected']) for x in rows)}")

train = build(TRAIN, 300, 23, longer_target=0.5); val = build(VAL, 50, 99, longer_target=0.5)
stats(train, "train"); stats(val, "val")
for name, rows in [("train", train), ("val", val)]:
    with open(os.path.join(OUTDIR, f"{name}_v3.jsonl"), "w") as f:
        for x in rows: f.write(json.dumps({k: x[k] for k in ("prompt","chosen","rejected")}, ensure_ascii=False) + "\n")
    with open(os.path.join(OUTDIR, f"{name}_v3_errtags.jsonl"), "w") as f:
        for x in rows: f.write(json.dumps({"prompt": x["prompt"][:80], "error": x["_err"]}) + "\n")

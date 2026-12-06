import json, re, textwrap
VO = 0.6  # voice starts 0.6 s into the proof clip

def caps(fn):
    out = []
    for a, b, s in json.load(open(fn)):
        s = s.replace("sixty-three fifty-one", "6351").replace("eight-oh-six", "806")
        if len(s) <= 72: out.append([a, b, s]); continue
        # split at a comma/colon near the middle
        cut = [m.end() for m in re.finditer(r"[,:]\s", s)]
        mid = len(s) / 2
        c = min(cut, key=lambda x: abs(x - mid)) if cut else s.rfind(" ", 0, int(mid))
        t = a + (b - a) * c / len(s)
        out += [[a, round(t, 2), s[:c].strip()], [round(t, 2), b, s[c:].strip()]]
    return out

def at(x): return f'data-at="{x}"'
def kick(t, x=0): return f'<div class="kick" {at(x)}>{t}</div>'
def ttl(t, x=0.1): return f'<div class="ttl" {at(x)}>{t}</div>'

def spec(name, scenes, capfile, dur):
    S = [dict(t0=round(a + (VO if a > 0 else 0), 2), t1=round(b + VO, 2), html=h) for a, b, h in scenes]
    S[-1]["t1"] = dur
    js = "const SPEC=" + json.dumps(dict(dur=dur, vo_at=VO, scenes=S, caps=caps(capfile))) + ";"
    open(f"/home/claude/films/proof/{name}/spec.js", "w").write(js)

# ---------------- MINER ----------------
mq = ('<div class="card doc" style="width:1420px">'
      'Supplier shall deliver <mark data-hi="4.6">500 laptops</mark> to Buyer by <mark data-hi="5.6">1 November 2026</mark>. '
      'Late delivery damages are <mark data-hi="8.6">0.5%</mark> of the order price of <mark data-hi="9.6">EUR 200,000</mark> per day of delay '
      'after a <mark data-hi="12.0">5-day grace period</mark>, <mark data-hi="13.6">capped at 10%</mark> of the order price. '
      'As of 20 November 2026: all 500 laptops were <mark data-hi="16.4">delivered on 18 November 2026</mark>. What damages, if any, apply?</div>')
ma = ('<div class="card mono2" style="width:1500px">'
      f'<div {at(0.5)}><span class="k">POST</span> 34-39-1-153.sslip.io/miner/contract-audit  <span class="k">→ engine</span> calc_ld</div><br>'
      f'<div {at(0.9)}>Deliver by 2026-11-01: delivered 2026-11-18 <span class="o">-> 17 days late</span></div>'
      f'<div {at(4.4)}>Grace period: 5 days <span class="o">-> 12 chargeable days</span></div>'
      f'<div {at(8.6)}>12 days x 0.5%/day = 6%, <span class="g">within the 10% cap</span></div>'
      f'<div {at(12.4)} style="margin-top:22px"><span class="k">verdict</span> <span class="r">Non-compliant</span>   <span class="k">damages</span> <span style="font:800 64px Inter;color:#fff">EUR 12,000</span></div></div>')
mx = (f'<div style="text-align:center">{kick("Why a specialist")}'
      f'<div class="big" {at(0.2)}>Exact.</div><div class="big" style="color:var(--acc)" {at(1.8)}>Checkable.</div></div>')
mr = (f'{kick("Paid on Telegraph · Release Check, Sun 6 Dec")}{ttl("16 paid second opinions")}'
      '<div class="card mono2" style="width:1500px">'
      f'<div {at(1.0)}><span class="k">epoch</span> 130  <span class="k">rail</span> escrow  <span class="k">price</span> 10000 µUSDC each</div><br>'
      f'<div {at(2.2)}><span class="k">HOLD    #6351</span> receipt 0x054620d326ba1f2bc742cbc5b08a3bbf08124dc133e07f0139c1aff41583c918</div>'
      f'<div {at(3.4)}><span class="k">RELEASE #6351</span> receipt 0xfe1c2e3d452f9a18d154d30589e7d8c82e99d56547fee0c44383f9757462f515</div>'
      f'<div {at(4.6)} class="k">… 16 runs, 32 receipts in the live log: /app/api/runs</div></div>')
mn = (f'{kick("Node record · devnode.telegraphprotocol.com/api/miners/6351/validation")}'
      '<div class="card mono2" style="width:1500px;font-size:27px">'
      '{ "registration_id": 6351, "slug": "sensei-contract-audit",\n'
      '  "activation_status": <mark data-hi="6.8">"active"</mark>,\n'
      '  "intent_id": "CONTRACT_OBLIGATION_AUDIT_GENERAL",\n'
      '  "state": <mark data-hi="1.6">"approved"</mark>, "basis": "graded",\n'
      '  "asked": 5, "graded": 5, <mark data-hi="3.4">"passed": 4</mark>,\n'
      '  "reason": <mark data-hi="4.6">"passed 4 of 5 graded questions; needed 3"</mark>,\n'
      '  "decided_at": <mark data-hi="2.2">"2026-12-05T22:03:33Z"</mark>, <mark data-hi="7.6">"routable": true</mark> }</div>')
mh = (f'{kick("The honest path")}{ttl("Fixed, retested, proven", 0.1)}<div style="width:1500px">'
      f'<div {at(1.8)}><span class="pill">Validation 2/5</span><span class="pill">2/5</span><span class="pill" style="border-left-color:#3ddc84">4/5 approved</span></div>'
      f'<div {at(3.4)}><span class="pill">First app run: 4 wrong answers</span><span class="pill" style="border-left-color:#3ddc84">Fixed · re-run 6/6</span></div>'
      f'<div {at(7.6)}><span class="pill" style="border-left-color:#3ddc84">Regression suite 320/320</span></div></div>')
me = (f'<div style="text-align:center">{kick("Track 02 · Miners")}<div class="big" {at(0.2)}>Miner #6351</div>'
      f'<div class="s" style="font-size:38px;margin-top:18px" {at(0.9)}>Contract audits you can check, for one cent each.</div>'
      f'<div class="mid" style="font:500 26px Liberation Mono;color:#8a909b;margin-top:34px" {at(1.6)}>github.com/defisensei-maxxing/telegraph-coa-evaluator</div></div>')
spec("miner", [(0, 18.9, mq), (18.9, 34.52, ma), (34.52, 39.39, mx), (39.39, 48.99, mr), (48.99, 57.8, mn), (57.8, 71.23, mh), (71.23, 76.4, me)],
     "pm.json", 76.4 + VO + 3.0)

# ---------------- EVAL ----------------
eq = (f'{kick("One of the 40 rows · CONTRACT_OBLIGATION_AUDIT")}'
      '<div class="card doc" style="width:1420px">Penrose Software shall purchase <mark data-hi="5.5">at least 1,200 units</mark> in each calendar quarter. '
      'Any purchases above the quarterly minimum <mark data-hi="8.6">may be carried forward to satisfy a shortfall in the immediately preceding quarter</mark>. '
      'They ordered <mark data-hi="14.0">960 in the first quarter</mark> and then <mark data-hi="16.4">1,500 in the second</mark>. Are they in breach for the first quarter?</div>')
ea = ('<div class="row">'
      f'<div class="card doc" style="width:700px;font-size:27px" {at(0.2)}><div class="g" style="font:800 30px Inter;margin-bottom:10px">✓ Chosen</div>No. Q1 fell 240 units short, but Q2\'s surplus of 300 units <mark data-hi="1.8">may be carried back</mark> to the immediately preceding quarter, which covers the 240-unit gap. <b>No breach.</b></div>'
      f'<div class="card doc" style="width:700px;font-size:27px" {at(6.6)}><div class="r" style="font:800 30px Inter;margin-bottom:10px">✗ Rejected</div>Yes. Penrose bought only 960 units in Q1, 240 below the minimum. <mark data-hi="11.0">The Q2 surplus cannot repair an earlier quarter</mark>, so Q1 is a breach.</div></div>'
      f'<div style="text-align:center;margin-top:30px;font:800 46px Inter" {at(17.0)}>One mistake. <span style="color:var(--acc)">The verdict flips.</span></div>')
fams = ["Minimum-purchase carry-forward", "LD with grace and cap", "Business-day notice", "SLA credit tiers", "Late-payment interest",
        "Order of precedence", "Cure period", "Auto-renewal window", "Confidentiality survival", "Force-majeure extension"]
ef = (f'{kick("Every pair: exactly one realistic slip")}{ttl("10 families")}<div style="width:1500px">' +
      "".join(f'<span class="pill" {at(1 + i * 0.45)}>{f}</span>' for i, f in enumerate(fams)) +
      f'<div class="card mono2" style="margin-top:22px" {at(8.8)}><span class="k">"truth":</span> "Q1 breach: no (carry-back of 300 surplus units covers the 240 shortfall)."\n<span class="k">"provenance":</span> synthetic · scripts/gen_evalpool.py</div></div>')
en = (f'{kick("Node · devnode.telegraphprotocol.com/api/evalpool")}'
      '<div class="card mono2" style="width:1500px;font-size:27px">'
      f'<div {at(0.2)}><span class="k">submissions/mine</span>  count: <mark data-hi="1.6">40</mark>   status: <mark data-hi="2.4">"eligible" × 40</mark></div><br>'
      f'<div {at(3.6)}><span class="k">status</span>  intent: CONTRACT_OBLIGATION_AUDIT</div>'
      f'<div {at(4.2)}>  rows: <mark data-hi="5.0">205</mark>   submitters: <mark data-hi="6.4">3</mark>   activation_epoch: <mark data-hi="8.2">131</mark></div>'
      f'<div {at(4.8)}>  quality_rules_version: "evalpool-quality-v2"</div></div>')
eb = (f'<div style="text-align:center">{kick("Why harder rows")}'
      f'<div class="big" {at(0.3)}>29 / 29</div><div class="s" style="font-size:36px" {at(1.2)}>base model on the old pool: no room to tell judges apart</div>'
      f'<div style="font:800 56px Inter;color:var(--acc);margin-top:26px" {at(6.6)}>Harder questions fix that.</div></div>')
ee = (f'<div style="text-align:center">{kick("Track 03 · Evaluators")}<div class="big" {at(0.2)}>40 hard eval pairs</div>'
      f'<div class="s" style="font-size:38px;margin-top:18px" {at(0.9)}>40 / 40 accepted · eligible · live since epoch 131</div>'
      f'<div class="mid" style="font:500 26px Liberation Mono;color:#8a909b;margin-top:34px" {at(1.6)}>data/evalpool/coa_hard_v1.jsonl</div></div>')
spec("eval", [(0, 20.41, eq), (20.41, 39.73, ea), (39.73, 52.88, ef), (52.88, 63.38, en), (63.38, 71.48, eb), (71.48, 78.0, ee)],
     "pe.json", 78.0 + VO + 3.5)

# ---------------- ADAPTER ----------------
aj = (f'<div style="text-align:center">{kick("What it does")}{ttl("A judge for contract audits")}'
      '<div class="row" style="justify-content:center;align-items:center">'
      f'<div class="card doc" style="width:420px;font-size:26px" {at(1.2)}>Question<br><span class="k">+ answer A</span><br><span class="k">+ answer B</span></div>'
      f'<div style="font:800 60px Inter;color:var(--acc)" {at(2.2)}>→</div>'
      f'<div class="card" style="font:800 40px Inter" {at(2.6)}>Adapter #806</div>'
      f'<div style="font:800 60px Inter;color:var(--acc)" {at(3.2)}>→</div>'
      f'<div class="card doc" style="width:330px;font-size:28px" {at(3.6)}><span class="g">A ✓ scores higher</span><br><span class="r">B ✗</span></div></div>'
      f'<div class="card mono2" style="width:1300px;margin:34px auto 0;text-align:left" {at(5.4)}>LoRA · foundation ec915083…b726 (Telegraph\'s new fine-tuned)\n717 training rows in real miner style · scripts/build_v4.py</div>'
      '</div>')
ab = (f'{kick("50 held-out pairs, never seen in training")}{ttl("54% → 78%, and 92% with a reference")}<div style="width:1300px">'
      f'<div class="lab" {at(0.4)}>No reference · base model</div><div class="bar" style="background:#3a3f4a;color:#f2efe8" data-grow="540,0.6" {at(0.4)}>54%</div>'
      f'<div class="lab" {at(5.8)}>No reference · with adapter #806</div><div class="bar" style="background:#ff5b1f" data-grow="780,6.0" {at(5.8)}>78%</div>'
      f'<div class="lab" {at(8.6)}>With reference · base 58% → adapter</div><div class="bar" style="background:#3ddc84" data-grow="920,8.8" {at(8.6)}>92%</div></div>')
an = (f'<div style="text-align:center">{kick("Network test · sample from epoch 126")}'
      f'<div class="big" {at(2.4)}><span data-count="0,28,2.4,4.6,0">0</span> / 29</div>'
      f'<div style="font:800 56px Inter;color:var(--acc)" {at(6.2)}>96.6% win rate</div></div>')
ar = (f'{kick("Node record · /engine/validator/v1/wasm/806")}'
      '<div class="card mono2" style="width:1500px;font-size:27px">'
      '"ActivationStatus": <mark data-hi="1.0">"rejected"</mark>,\n"RejectionReason": "lost the competition for CONTRACT_OBLIGATION_AUDIT:\n  <mark data-hi="2.6">won 28 of 29 pairs</mark>, not at least 2 more than the foundation\n  (its own score, no adapter) <mark data-hi="5.0">at 29 of 29</mark> on the same sample",\n'
      '"candidate_win_rate": 0.9655, "incumbent_win_rate": 1, <mark data-hi="8.4">"replacement_margin_pairs": 2</mark></div>'
      f'<div style="font:800 46px Inter;margin-top:30px;text-align:center" {at(11.6)}>A fair rule: <span style="color:var(--acc)">a new judge must clearly win.</span></div>')
al = (f'<div style="text-align:center">{kick("What the result taught me")}'
      f'<div class="big" style="font-size:96px" {at(0.3)}>The pool was too easy.</div>'
      f'<div style="font:800 56px Inter;color:var(--acc);margin-top:26px" {at(6.6)}>→ 40 harder pairs, now live in that pool</div></div>')
ap = (f'{kick("Public, so anyone can re-run it")}<div class="card mono2" style="width:1500px">'
      f'<div {at(0.6)}><span class="k">runnable</span>  https://34-39-1-153.sslip.io/v4/runnable</div>'
      f'<div {at(1.6)}><span class="k">file</span>      /files/v4/CONTRACT_OBLIGATION_AUDIT.safetensors</div>'
      f'<div {at(2.6)}><span class="k">keccak</span>    0x54ceadc6a36a135d741f72dded11e1225bbe67625392b86519b0e563c1f915ed</div>'
      f'<div {at(3.6)}><span class="k">registered</span> 5 Dec 2026 · registrationId 806</div></div>')
ae = (f'<div style="text-align:center">{kick("Track 03 · Evaluators")}<div class="big" {at(0.2)}>Adapter #806</div>'
      f'<div class="s" style="font-size:38px;margin-top:18px" {at(0.9)}>Built, tested in the open, and honest about the result.</div>'
      f'<div class="mid" style="font:500 26px Liberation Mono;color:#8a909b;margin-top:34px" {at(1.6)}>github.com/defisensei-maxxing/telegraph-coa-evaluator</div></div>')
spec("adapter", [(0, 17.46, aj), (17.46, 29.62, ab), (29.62, 37.83, an), (37.83, 56.7, ar), (56.7, 67.22, al), (67.22, 72.92, ap), (72.92, 78.29, ae)],
     "pa.json", 78.29 + VO + 7.5)
print("ok")

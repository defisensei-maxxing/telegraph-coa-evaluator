# Real runs, transcribed from the live app log / API (6 Dec 2026). Used only to re-render the real UI at 2x.
P="0xE1323Ae7196b181FFDeDff4092086c58879eC1c9"
def a(route,mid,name,v,summ,rh):
    return {"route":route,"miner_id":mid,"miner_name":name,"verdict":v,"summary":summ,
            "receipt":{"receipt_hash":rh,"epoch_id":130,"amount_uusdc":"10000","rail":"escrow"},"error":None}
CS="ChainSight — Universal Intelligence & Data Oracle"; SE="Sensei Contract Obligation Auditor"
R1="routed (best-ranked miner)"; R2="direct second opinion (miner 6351)"
HOLD={"decision":"HOLD","why":"Both audits say Non-compliant. Do not release until the breach is resolved.","seconds":14.9,"payer":P,"spent_uusdc":20000,
 "audits":[a(R1,"6204",CS,"Non-compliant","Obligation: Unmet - the vendor has fulfilled the design-spec deadline but has not delivered the required beta release by 2026-06-30.","0x4aad7e5964745955409d08446e5d9532c3624ce58ac6d5717e2ceb3b6e673f4b"),
           a(R2,"6351",SE,"Non-compliant","1 of 2 obligations OVERDUE as of 2026-12-01: OB-2 (Vendor shall deliver the beta release by 2026-06-30, due 2026-06-30, 154 days late).","0x054620d326ba1f2bc742cbc5b08a3bbf08124dc133e07f0139c1aff41583c918")]}
RELEASE={"decision":"RELEASE","why":"Both independent audits found every obligation met.","seconds":15.2,"payer":P,"spent_uusdc":20000,
 "audits":[a(R1,"6204",CS,"Compliant","Met - The consultant delivered the final report before the 2026-05-31 deadline (on 2026-05-28) and the client paid the USD 8,000 within 30 days of receipt (by 2026-06-20).","0x6a24b3970d928c69d2613e4bcce32fe00e9950886ebc17d2d58ac24fc717db77"),
           a(R2,"6351",SE,"Compliant","No overdue obligations as of 2026-07-15 (2 met, 0 met late, 0 pending, 0 not met). Payment total: USD 8,000.","0xfe1c2e3d452f9a18d154d30589e7d8c82e99d56547fee0c44383f9757462f515")]}
DISAGREE={"decision":"HOLD","why":"The two providers disagree (Non-compliant vs Compliant). Held for human review before money moves.","seconds":11.2,"payer":P,"spent_uusdc":20000,
 "audits":[a(R1,"6204",CS,"Non-compliant","Unmet - The payment is conditioned on full delivery of all 500 laptops, but only 420 were delivered, so the delivery obligation has not been satisfied.","0x930804da4e76d707753e8ec9f051da83d3834cc482f5ade75ae4934f45abf0b9"),
           a(R2,"6351",SE,"Compliant","No overdue obligations as of 2026-11-20 (1 met, 0 met late, 0 pending, 0 not met).","0x20938fb188b284cb2d41978b7268b56e741bb34312733c1ae7089b0abc95bb55")]}
DISAGREE_CONTRACT="Vendor shall deliver 500 laptops to Customer by 1 November 2026. Payment of USD 400,000 is due on full delivery. As of 20 November 2026: Vendor delivered 420 laptops on 30 October 2026; the remaining 80 have not arrived. Should the milestone payment be released?"
def L(t,d,v1,v2,old=False): return {"t":t,"decision":d,"audits":[{"verdict":v1,"miner_id":"6204"},{"verdict":v2,"miner_id":"6351"}],"spent_uusdc":20000}
LOG=[L("2026-12-06T10:08:13Z","RELEASE","Compliant","Compliant"),L("2026-12-06T10:07:41Z","HOLD","Non-compliant","Non-compliant"),
 L("2026-12-06T09:48:36Z","HOLD","Non-compliant","Non-compliant"),L("2026-12-06T09:23:18Z","RELEASE","Compliant","Compliant"),
 L("2026-12-06T09:23:04Z","HOLD","Non-compliant","Non-compliant"),L("2026-12-06T09:22:49Z","RELEASE","Compliant","Compliant"),
 L("2026-12-06T09:22:34Z","HOLD","Non-compliant","Non-compliant"),L("2026-12-06T09:22:22Z","HOLD","Non-compliant","Non-compliant"),
 L("2026-12-06T09:22:05Z","RELEASE","Compliant","Compliant"),L("2026-12-06T09:19:35Z","RELEASE","Compliant","Compliant"),
 L("2026-12-06T09:19:18Z","HOLD","Non-compliant","Unclear"),L("2026-12-06T09:19:05Z","HOLD","Compliant","Unclear"),
 L("2026-12-06T09:18:52Z","HOLD","Non-compliant",None),L("2026-12-06T09:18:41Z","HOLD","Non-compliant","Compliant"),
 L("2026-12-06T09:18:27Z","RELEASE","Compliant","Compliant"),L("2026-12-06T09:17:15Z","RELEASE","Compliant","Compliant")]

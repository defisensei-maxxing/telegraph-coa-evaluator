"""Check the engine against gen_v4 scenarios, whose correct answers are computed independently."""
import sys, re, json, random, importlib.util, collections
sys.path.insert(0, "miner"); from engine import audit
spec = importlib.util.spec_from_file_location("g", "scripts/gen_v4.py"); g = importlib.util.module_from_spec(spec)
sys.argv = ["x", "/tmp/v4test"]; spec.loader.exec_module(g)
g.R.seed(777)
VERD = re.compile(r"\((Compliant|Partially compliant|Non-compliant|Unclear)\)|Verdict is (Unclear|Compliant|Non-compliant)|AUDIT VERDICT: (CONTRACT BREACH|NON-COMPLIANT)")
res = collections.defaultdict(lambda: [0, 0, 0]); fails = []
for fn, _ in g.FAMS:
    for _ in range(40):
        p, good, _e = fn()
        m = VERD.search(good); exp = next(x for x in m.groups() if x)
        exp = "Non-compliant" if exp in ("CONTRACT BREACH", "NON-COMPLIANT") else exp
        r = audit(p); out = json.dumps(r)
        nums = set(re.findall(r"\b\d[\d,]*\.?\d*\b(?=d\b| days| min|%|\))", good)) | set(re.findall(r"(?:USD|EUR|GBP|INR|AUD|SGD) [\d,]+", good))
        hit = sum(1 for n in nums if n in out) / max(1, len(nums))
        k = res[fn.__name__]; k[0] += 1; k[1] += (r["verdict"] == exp); k[2] += hit
        if r["verdict"] != exp and len(fails) < 12: fails.append((fn.__name__, exp, r["verdict"], r.get("engine"), p[:260], r["summary"][:200]))
for k, (n, v, h) in res.items(): print(f"{k:18s} verdict {v}/{n}  key numbers found {100*h/n:.0f}%")
for f in fails: print("\nFAIL", f)

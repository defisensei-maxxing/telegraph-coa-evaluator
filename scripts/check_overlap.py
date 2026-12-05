"""Check v4 training prompts against the held-out cross-test prompts (exact + word-trigram Jaccard)."""
import json, re, sys
def tri(s):
    w = re.findall(r"[a-z0-9]+", s.lower()); return {tuple(w[i:i+3]) for i in range(len(w)-2)}
train = [json.loads(l) for l in open(sys.argv[1])]
test = [json.loads(l) for l in open(sys.argv[2])]
worst = []
for t in test:
    tt = tri(t["prompt"]); best = max(((len(tt & tri(r["prompt"])) / max(1, len(tt | tri(r["prompt"]))), r["prompt"]) for r in train))
    exact = any(r["prompt"] == t["prompt"] or r["chosen"] == t["chosen"] for r in train)
    print(f'{t["id"]}: exact={exact} max_trigram_jaccard={best[0]:.2f}')
    worst.append(best[0])
print("max overall:", round(max(worst), 2))

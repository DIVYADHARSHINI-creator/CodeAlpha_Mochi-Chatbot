"""Evaluate the bot on unseen test questions. Usage: python scripts/evaluate.py [-v]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.engine import FAQBot

bot = FAQBot(ROOT / "data" / "faqs.json")
fname = "holdout.json" if "--holdout" in sys.argv else "test_cases.json"
cases = json.loads((ROOT / "tests" / fname).read_text(encoding="utf-8"))
verbose = "-v" in sys.argv
ok = top3 = 0
wrong = []
for q, want in cases["in_scope"]:
    r = bot.ask(q)
    ranked = [f["id"] for f, _ in bot.rank(q)[:3]]
    hit = r["type"] == "answer" and r["id"] == want
    soft = want in ranked
    ok += hit
    top3 += soft
    if not hit:
        wrong.append((q, want, r.get("id") or r["type"], r.get("confidence")))
oos_ok = 0
oos_bad = []
for q in cases["out_of_scope"]:
    r = bot.ask(q)
    good = r["type"] in ("fallback", "clarify")
    oos_ok += good
    if not good:
        oos_bad.append((q, r.get("id"), r.get("confidence")))
n, m = len(cases["in_scope"]), len(cases["out_of_scope"])
print(f"In-scope  exact answer: {ok}/{n} = {ok/n:.1%}   (correct FAQ in top-3: {top3/n:.1%})")
print(f"Out-of-scope refused:   {oos_ok}/{m} = {oos_ok/m:.1%}")
for w in wrong:
    print("  MISS:", w)
for w in oos_bad:
    print("  FALSE ANSWER:", w)

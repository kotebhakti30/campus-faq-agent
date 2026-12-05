"""
Runs every question in test_questions.csv through the agent and reports:
  - accuracy on answerable questions
  - accuracy on outdated-circular traps
  - correct refusals on out-of-scope questions
  - hallucinations (answered when it should have refused)
Saves results.csv. Open it and review the 'manual_check' column yourself:
automatic keyword checks are a first pass, not the final truth.
"""
import csv
from agent import Retriever, load_chunks, answer

retriever = Retriever(load_chunks())
rows, stats = [], {}

with open("test_questions.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        r = answer(row["question"], retriever)
        qtype = row["type"]
        if qtype == "out_of_scope":
            ok = not r["answered"]
        else:
            kws = [k.strip().lower() for k in row["expected_keywords"].split("|") if k.strip()]
            ok = r["answered"] and all(k in r["answer"].lower() for k in kws)
        s = stats.setdefault(qtype, [0, 0])
        s[0] += ok
        s[1] += 1
        rows.append({**row, "agent_answer": r["answer"], "sources": "; ".join(r["sources"]),
                     "mode": r["mode"], "auto_pass": ok, "manual_check": "", "notes": ""})

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print("\n=== RESULTS ===")
for t, (ok, n) in stats.items():
    print(f"{t:15s} {ok}/{n}")
oos = [r for r in rows if r["type"] == "out_of_scope" and not r["auto_pass"]]
print(f"Hallucinations (answered out-of-scope questions): {len(oos)}")
for r in rows:
    if not r["auto_pass"]:
        print(f"\nFAILED #{r['id']}: {r['question']}\n  -> {r['agent_answer'][:150]}")

"""python evaluate.py doc.pdf before|after   then fill 'correct' and 'made_up' (1/0).
   python evaluate.py report"""
import csv, sys
import config as C
import assistant as A

def run(pdf, name):
    for k, v in C.RUNS[name].items(): setattr(C, k, v)
    qs = list(csv.DictReader(open("questions.csv", encoding="utf-8-sig")))
    if len(qs) != 25 or any(not q["question"].strip() for q in qs):
        sys.exit("Fill all 25 questions in questions.csv first.")
    idx, rows = A.Index(pdf, C.METHOD), []
    for q in qs:
        answer, hits, secs = A.ask(idx, q["question"])
        pages = [h["page"] for h in hits]
        mem = sum(m["size"] for m in A.api("/api/ps")["models"]) / 1e9
        rows.append({**q, "answer": answer, "pages_used": " ".join(map(str, pages)),
            "passages": "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits),
            "page_hit": int(int(q["expected_page"]) in pages) if q["expected_page"] else "",
            "seconds": round(secs, 2), "model_memory_gb": round(mem, 2), "correct": "", "made_up": ""})
        print(q["id"], round(secs, 1), "s")
    with open(f"results_{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)

def report():
    out = ["# Results", "", "| Run | Accuracy | Made up | Page hit | Avg seconds | Peak model memory GB |", "|---|---|---|---|---|---|"]
    fails = []
    for name in C.RUNS:
        r = list(csv.DictReader(open(f"results_{name}.csv", encoding="utf-8-sig")))
        if any(x["correct"] not in ("0", "1") or x["made_up"] not in ("0", "1") for x in r):
            sys.exit(f"Score every row in results_{name}.csv with 1 or 0.")
        hit = [int(x["page_hit"]) for x in r if x["page_hit"]]
        out.append(f"| {name} | {sum(int(x['correct']) for x in r)}/25 | {sum(int(x['made_up']) for x in r)}/25 | "
                   f"{sum(hit)}/{len(hit)} | {sum(float(x['seconds']) for x in r)/25:.1f} | "
                   f"{max(float(x['model_memory_gb']) for x in r):.2f} |")
        bad = sorted((x for x in r if x["correct"] == "0"), key=lambda x: x["made_up"] != "1")
        fails += ["", f"## Failures in the '{name}' run (made-up answers first)"] + [
            f"- Q{x['id']}: {x['question']} | expected: {x['expected_answer']} | got: {' '.join(x['answer'].split())} | pages: {x['pages_used']}"
            for x in bad]
    text = "\n".join(out + fails) + "\n"
    open("RESULTS.md", "w", encoding="utf-8").write(text)
    print(text)

if __name__ == "__main__":
    if sys.argv[1:] == ["report"]: report()
    elif len(sys.argv) == 3 and sys.argv[2] in C.RUNS: run(sys.argv[1], sys.argv[2])
    else: sys.exit(__doc__)

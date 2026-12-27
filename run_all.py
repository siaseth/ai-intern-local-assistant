"""One command: runs both tests, gives provisional scores, writes RESULTS.md."""
import csv, platform, re, sys
import evaluate as E

def has(word, text):
    return re.search(r"(?<![\w.])" + re.escape(word) + r"(?!\w|\.\d)", text, re.I)

def score(row):
    text = re.sub(r"\[?\bpages? \d+\]?", " ", row["answer"], flags=re.I)
    refused = "not found in the document" in text.lower()
    if row["type"] == "not_in_document":
        ok, made = refused, not refused
    else:
        ok = not refused and all(any(has(w, text) for w in g.split("|")) for g in row["keywords"].split(";"))
        made = not ok and not refused
    row["correct"], row["made_up"] = int(ok), int(made)

pdf = sys.argv[1] if len(sys.argv) > 1 else "document.pdf"
for name in E.C.RUNS:
    E.run(pdf, name)
    path = f"results_{name}.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    for r in rows: score(r)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
E.report()
with open("RESULTS.md", "a", encoding="utf-8") as f:
    f.write(f"\nMeasured on: {platform.platform()}. Model: {E.C.MODEL}. "
            "Scores are automatic keyword checks and must be verified by hand.\n")
print(open("RESULTS.md", encoding="utf-8").read())

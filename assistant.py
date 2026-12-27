"""On-device document Q&A with page citations. Needs Ollama running locally."""
import json, math, re, sys, time, urllib.request
from collections import Counter
from pypdf import PdfReader
import config as C

REFUSE = "Not found in the document."

def api(path, body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request("http://localhost:11434" + path, data, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))

def words(t): return re.findall(r"[a-z0-9]+", t.lower())

def chunk(pdf):
    out = []
    for page, p in enumerate(PdfReader(pdf).pages, 1):
        text = " ".join((p.extract_text() or "").split())
        head = re.search(r"AICTE Model Curriculum for UG .{0,150}?\(AI&DS\)\)\s*(\d*)", text)
        printed = head.group(1) if head else ""
        if head: text = text.replace(head.group(0), " ")
        w = text.split()
        if len(w) < 8: continue  # blank and divider pages
        step = C.CHUNK_WORDS - C.OVERLAP
        for i in range(0, max(len(w) - C.OVERLAP, 1 if w else 0), step):
            out.append({"page": page, "printed": printed, "text": " ".join(w[i:i + C.CHUNK_WORDS])})
    return out

def embed(texts):
    return api("/api/embed", {"model": C.EMBED_MODEL, "input": texts})["embeddings"]

class Index:
    def __init__(self, pdf, method):
        self.method, self.chunks = method, chunk(pdf)
        if not self.chunks: sys.exit("No text found. Use a text PDF, not a scanned one.")
        self.tf = [Counter(words(c["text"])) for c in self.chunks]
        self.df = Counter(t for tf in self.tf for t in tf)
        self.avg = sum(sum(t.values()) for t in self.tf) / len(self.tf)
        if method == "hybrid":
            self.vec = []
            for i in range(0, len(self.chunks), 32):
                self.vec += embed([c["text"] for c in self.chunks[i:i + 32]])

    def bm25(self, q):
        n, scores = len(self.chunks), []
        for tf in self.tf:
            size, s = sum(tf.values()), 0.0
            for t in set(words(q)):
                if t in tf:
                    idf = math.log(1 + (n - self.df[t] + .5) / (self.df[t] + .5))
                    s += idf * tf[t] * 2.5 / (tf[t] + 1.5 * (.25 + .75 * size / self.avg))
            scores.append(s)
        return scores

    def search(self, q):
        rank = lambda s: sorted(range(len(s)), key=lambda i: -s[i])
        order = rank(self.bm25(q))
        if self.method == "hybrid":
            v = embed([q])[0]
            cos = [sum(a*b for a, b in zip(v, d)) / (math.hypot(*v) * math.hypot(*d)) for d in self.vec]
            fused = [0.0] * len(self.chunks)
            for o in (order, rank(cos)):
                for r, i in enumerate(o): fused[i] += 1 / (60 + r)
            order = rank(fused)
        return [self.chunks[i] for i in order[:C.TOP_K]]

def ask(index, q):
    start = time.time()
    hits = index.search(q)
    ctx = "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits)
    system = ("Answer only from the passages. Be short and cite pages like [page 4]. "
              f"If the passages do not contain the answer, reply exactly: {REFUSE}")
    r = api("/api/chat", {"model": C.MODEL, "stream": False,
        "options": {"temperature": 0, "num_ctx": 4096},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": f"{ctx}\n\nQuestion: {q}"}]})
    return r["message"]["content"].strip(), hits, time.time() - start

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("Usage: python assistant.py document.pdf")
    idx = Index(sys.argv[1], C.METHOD)
    print("Ready. Empty line to quit.")
    while q := input("\nQuestion: ").strip():
        answer, hits, secs = ask(idx, q)
        print(f"\n{answer}\n\nPassages used ({secs:.1f}s):")
        for n, h in enumerate(hits, 1):
            label = f" (page number printed on it: {h['printed']})" if h["printed"] else ""
            print(f"\n--- Passage {n}: PDF page {h['page']}{label} ---\n{h['text']}")

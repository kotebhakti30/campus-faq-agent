"""
Campus FAQ Agent - answers ONLY from your college documents,
shows the source of every answer, and says "I don't know" otherwise.

Run:  python agent.py            (interactive chat)
      python agent.py "question" (single question)

Works in two modes:
  1. No API key  -> "extractive" mode: returns the best matching passage.
  2. ANTHROPIC_API_KEY set -> Claude writes a short answer using ONLY the
     retrieved passages, and must refuse if the answer is not there.
"""
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path

DOCS_DIR = Path(__file__).parent / "docs"
TOP_K = 3
MIN_COVERAGE = 0.4   # share of question keywords the best passage must contain
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
REFUSAL = "I don't know based on the college documents. Please contact the college office."

STOPWORDS = set("""a an the is are was were be been am do does did can could should would will may
i me my we our you your it its of in on at to for from by with and or if then than so as about
what when where who whom which how much many any there this that these those get give tell
college student students long need needed percentage required""".split())


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for w in words:
        if w in STOPWORDS:
            continue
        if len(w) > 3 and w.endswith("s"):
            w = w[:-1]
        out.append(w)
    return out


# ---------- 1. Load and chunk documents ----------
def load_chunks(docs_dir=DOCS_DIR):
    chunks = []
    months = {m: i for i, m in enumerate(
        ["january", "february", "march", "april", "may", "june", "july",
         "august", "september", "october", "november", "december"], 1)}
    for path in sorted(Path(docs_dir).glob("*")):
        if path.suffix.lower() == ".txt":
            pages = [path.read_text(encoding="utf-8")]
        elif path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            pages = [p.extract_text() or "" for p in PdfReader(str(path)).pages]
        else:
            continue
        m = re.search(r"Issued:\s*(\d+)\s+([A-Za-z]+)\s+(\d{4})", pages[0])
        issued = (int(m.group(3)), months.get(m.group(2).lower(), 0), int(m.group(1))) if m else (0, 0, 0)
        for page_no, page in enumerate(pages, start=1):
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", page) if p.strip()]
            header = paragraphs[0] if paragraphs else ""
            for para in paragraphs[1:] if len(paragraphs) > 1 else paragraphs:
                # keep the title/date block attached so the date is visible to the model
                chunks.append({
                    "source": path.name,
                    "page": page_no,
                    "issued": issued,
                    "text": para,
                    "context": header if para is not header else "",
                    "tokens": tokenize(para + " " + path.stem.replace("_", " ")),
                })
    return chunks


# ---------- 2. Retrieval (BM25 + keyword coverage) ----------
class Retriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.N = len(chunks)
        self.avgdl = sum(len(c["tokens"]) for c in chunks) / max(self.N, 1)
        df = Counter()
        for c in chunks:
            df.update(set(c["tokens"]))
        self.idf = {t: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def score(self, q_tokens, chunk, k1=1.5, b=0.75):
        tf = Counter(chunk["tokens"])
        dl = len(chunk["tokens"])
        s = 0.0
        for t in set(q_tokens):
            if t in tf:
                s += self.idf[t] * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * dl / self.avgdl))
        return s

    def search(self, question, k=TOP_K):
        q = tokenize(question)
        if not q:
            return [], 0.0
        scored = sorted(((self.score(q, c), c) for c in self.chunks), key=lambda x: -x[0])
        if scored and scored[0][0] > 0:
            # Fix for outdated circulars: among near-tied passages, newest document first.
            best = scored[0][0]
            near = [x for x in scored if x[0] >= 0.8 * best]
            near.sort(key=lambda x: x[1]["issued"], reverse=True)
            scored = near + [x for x in scored if x not in near]
        ranked = scored[:k]
        results = [c for s, c in ranked if s > 0]
        coverage = 0.0
        if results:
            best = set(results[0]["tokens"])
            coverage = sum(1 for t in set(q) if t in best) / len(set(q))
        return results, coverage


# ---------- 3. Answering ----------
SYSTEM_PROMPT = """You are a college FAQ assistant. Answer the student's question using ONLY the
passages provided. Rules:
- If the passages do not contain the answer, reply with exactly: NOT_IN_DOCUMENTS
- If two passages conflict, trust the one with the most recent 'Issued' date and say so.
- Keep the answer to 1-3 sentences. Do not add information that is not in the passages.
- Never use outside knowledge."""


def ask_claude(question, passages):
    import anthropic
    context = "\n\n".join(
        f"[{i}] {p['source']} (page {p['page']})\n{p['context']}\n{p['text']}"
        for i, p in enumerate(passages, 1)
    )
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
    )
    return msg.content[0].text.strip()


def answer(question, retriever, use_llm=None):
    """Returns dict: answer, answered (bool), sources (list), mode."""
    passages, coverage = retriever.search(question)
    if not passages or coverage < MIN_COVERAGE:
        return {"answer": REFUSAL, "answered": False, "sources": [], "mode": "refused-retrieval"}

    if use_llm is None:
        use_llm = bool(os.environ.get("ANTHROPIC_API_KEY"))

    if use_llm:
        text = ask_claude(question, passages)
        if "NOT_IN_DOCUMENTS" in text:
            return {"answer": REFUSAL, "answered": False, "sources": [], "mode": "refused-llm"}
        mode = "llm"
    else:
        text = passages[0]["text"].replace("\n", " ")
        mode = "extractive"

    sources = [f"{p['source']} (page {p['page']})" for p in passages[:2]] if mode == "llm" \
        else [f"{passages[0]['source']} (page {passages[0]['page']})"]
    return {"answer": text, "answered": True, "sources": sources, "mode": mode}


def main():
    retriever = Retriever(load_chunks())
    if len(sys.argv) > 1:
        questions = [" ".join(sys.argv[1:])]
    else:
        print("Campus FAQ Agent (type 'quit' to exit)")
        questions = None
    while True:
        q = questions[0] if questions else input("\nYou: ").strip()
        if q.lower() in {"quit", "exit"}:
            break
        r = answer(q, retriever)
        print(f"\nAgent: {r['answer']}")
        if r["sources"]:
            print("Source:", "; ".join(r["sources"]))
        if questions:
            break


if __name__ == "__main__":
    main()

# Campus FAQ Agent: Exam & Fee Rules Assistant

**Live demo:** https://campus-faq-agent-dev407.vercel.app  |  **Code:** this repo
|  **Portfolio write-up:** [PORTFOLIO.md](PORTFOLIO.md)

## Project structure
```
campus-faq-agent/
├── agent.py             # retrieval + refusal + (optional) Claude answers
├── evaluate.py          # runs the 30-question test set, writes results.csv
├── test_questions.csv   # 20 answerable, 3 outdated-circular traps, 7 out of scope
├── docs/                # source documents (replace with your college's)
├── tests/test_agent.py  # automated tests (pytest)
├── web/index.html       # browser demo, open it directly or host on GitHub Pages
└── results/             # saved evaluation runs (before and after fixes)
```

## 1. The problem
(2-3 lines. Example: Students at my college keep asking the office the same questions about exam rules, fees and attendance. The rules are spread across PDFs and some circulars are outdated. I built an assistant that answers only from the official documents, shows the source, and refuses when the answer is not there.)

## 2. How it works
1. Documents in `docs/` are split into paragraph chunks (each keeps its file name and page).
2. A BM25 keyword search finds the 3 most relevant chunks.
3. **Refusal rule:** if the best chunk matches less than 40% of the question's keywords, the agent says "I don't know" without calling any model.
4. **Outdated-circular rule:** when passages score similarly, the document with the newest `Issued:` date is used first.
5. With an API key, Claude writes a 1-3 sentence answer from those passages only and must reply `NOT_IN_DOCUMENTS` if the answer is missing. Without a key, the agent returns the best passage.

## 3. How I measured it
Test set: `test_questions.csv`, 30 questions (20 answerable, 3 outdated-circular traps, 7 out of scope).
Run `python evaluate.py`. Results are saved to `results.csv`.

| Version | Answerable | Outdated traps | Correct refusals | Hallucinations |
|---|---|---|---|---|
| v1 baseline | 16/20 | 1/3 | 7/7 | 0 |
| v2 after fixes | 17/20 | 3/3 | 7/7 | 0 |

## 4. What failed (be honest, this is the most valuable section)
- v1 refused 4 answerable questions because the refusal threshold (60% keyword match) was too strict. Lowering it to 40% fixed 3 of them without letting any out-of-scope question through.
- v1 quoted the 2024 late fee (Rs 50) instead of the 2025 one (Rs 100). Fixed by preferring the newest issued document.
- Still failing: Q3, Q15, Q17. Keyword search misses synonyms ("pass" vs "passing marks", "waiver" vs "tuition fee waiver"). Next step: embedding-based retrieval, or run in Claude mode and compare.

## 5. Responsible use
- Uses only official public documents. No student personal data is stored or sent.
- Every answer shows its source file and page.
- It refuses instead of guessing. It is a helper, and the college office remains the final authority.

## 6. Next steps
(Add after you replace the sample docs with real ones and re-run.)

## Run the tests
```
pytest -v            # 5 automated tests
python evaluate.py   # full 30-question evaluation
```

## Web demo
Open `web/index.html` in any browser (no server needed), or enable GitHub Pages on this repo to host it.

## Run it
```
pip install -r requirements.txt
python agent.py                      # chat
python evaluate.py                   # run the 30-question test
export ANTHROPIC_API_KEY=your_key    # optional: enables Claude answer mode
```

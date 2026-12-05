import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent import Retriever, load_chunks, answer

R = Retriever(load_chunks())


def ask(q):
    return answer(q, R, use_llm=False)


def test_answers_from_documents_with_source():
    r = ask("How much is the re-evaluation fee?")
    assert r["answered"] and "500" in r["answer"]
    assert "exam_rules" in r["sources"][0]


def test_uses_newest_circular_not_outdated_one():
    r = ask("What is the late fee per day for tuition?")
    assert "Rs 100" in r["answer"]
    assert "2025-26" in r["sources"][0]


def test_refuses_out_of_scope_questions():
    for q in ["What time does the library open?", "Who is the principal of the college?",
              "What is the Wi-Fi password?", "What is the hostel curfew time?"]:
        assert not ask(q)["answered"], q


def test_refusal_message_is_shown():
    assert "don't know" in ask("What is the canteen menu today?")["answer"].lower()


def test_condonation_rule():
    r = ask("Can I get condonation if my attendance is 70%?")
    assert r["answered"] and "medical certificate" in r["answer"]

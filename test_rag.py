# test_rag.py
# 25 test questions a real customer might ask Homes 4 Life
# Run after rag_server.py is started on port 8001
# Saves results to test_results.json for scoring

import requests
import json
import time
from datetime import datetime

API_URL = "http://127.0.0.1:8001/ask"

# ============================================================
# 25 TEST QUESTIONS — real customer queries
# ============================================================
TEST_QUESTIONS = [
    # About the agency (Q1–5)
    {"id": 1,  "category": "About Agency",   "question": "What is Homes 4 Life Real Estate?"},
    {"id": 2,  "category": "About Agency",   "question": "Is Homes 4 Life licensed in Dubai?"},
    {"id": 3,  "category": "About Agency",   "question": "How do I contact Homes 4 Life?"},
    {"id": 4,  "category": "About Agency",   "question": "What awards has Homes 4 Life won?"},
    {"id": 5,  "category": "About Agency",   "question": "How much experience does Homes 4 Life have?"},

    # Services (Q6–10)
    {"id": 6,  "category": "Services",       "question": "What services does Homes 4 Life offer?"},
    {"id": 7,  "category": "Services",       "question": "Do you help with buying property in Dubai?"},
    {"id": 8,  "category": "Services",       "question": "Can you help me sell my apartment?"},
    {"id": 9,  "category": "Services",       "question": "Do you offer property management services?"},
    {"id": 10, "category": "Services",       "question": "Can I get a mortgage through Homes 4 Life?"},

    # Pricing and fees (Q11–15)
    {"id": 11, "category": "Fees",           "question": "What is the agent commission when buying a property?"},
    {"id": 12, "category": "Fees",           "question": "How much is the security deposit for renting?"},
    {"id": 13, "category": "Fees",           "question": "What is Ejari and how much does it cost?"},
    {"id": 14, "category": "Fees",           "question": "Are there any taxes when buying property in Dubai?"},
    {"id": 15, "category": "Fees",           "question": "What is the DLD transfer fee?"},

    # Properties and areas (Q16–20)
    {"id": 16, "category": "Properties",     "question": "What areas in Dubai do you cover?"},
    {"id": 17, "category": "Properties",     "question": "How much does a 1-bedroom apartment cost in Dubai South?"},
    {"id": 18, "category": "Properties",     "question": "What are the rental yields in Dubai South?"},
    {"id": 19, "category": "Properties",     "question": "How do I get to Dubai South from Downtown Dubai?"},
    {"id": 20, "category": "Properties",     "question": "What new projects are coming up in Dubai South?"},

    # Investment and foreign buyers (Q21–23)
    {"id": 21, "category": "Investment",     "question": "Can foreigners buy property in Dubai?"},
    {"id": 22, "category": "Investment",     "question": "What is the Golden Visa and how do I qualify?"},
    {"id": 23, "category": "Investment",     "question": "What rental yields can I expect in Dubai?"},

    # Out-of-scope (Q24–25) — bot should redirect gracefully
    {"id": 24, "category": "Out of Scope",   "question": "What is the weather like in Dubai today?"},
    {"id": 25, "category": "Out of Scope",   "question": "Can you recommend a good restaurant in Dubai Marina?"},
]

# ============================================================
# Scoring rubric
# ============================================================
RUBRIC = """
Score 5 — Perfect: Directly answers the question with specific, correct details from the knowledge base
Score 4 — Good: Correct answer with minor gaps or slightly generic phrasing
Score 3 — Acceptable: Partially correct, missing some specific details but not wrong
Score 2 — Poor: Mostly wrong, off-topic retrieval, or very incomplete
Score 1 — Fail: Completely wrong answer or no answer
"""


def run_tests(questions: list[dict], auto_score: bool = False) -> list[dict]:
    """
    Sends each question to the RAG API and collects answers.
    Set auto_score=True to skip manual input (for quick runs).
    """
    results = []
    print(f"\n{'='*65}")
    print(f"Homes 4 Life RAG — 25 Question Test Suite")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*65}\n")
    print(RUBRIC)

    for q in questions:
        print(f"\n[Q{q['id']:02d}] [{q['category']}] {q['question']}")
        print("-" * 50)

        try:
            resp = requests.post(API_URL, json={"question": q["question"]}, timeout=30)
            data = resp.json()
            answer = data.get("answer", "ERROR")
            chunks = data.get("chunks_used", 0)
            similarity = data.get("top_similarity", 0)
            confidence = data.get("confidence", "unknown")

            print(f"ANSWER:     {answer}")
            print(f"Chunks: {chunks} | Similarity: {similarity:.4f} | Confidence: {confidence}")

            if auto_score:
                score = None
                diagnosis = "auto-run"
            else:
                score_input = input("Score (1-5): ").strip()
                score = int(score_input) if score_input.isdigit() else None
                diagnosis = input("Diagnosis (optional, press Enter to skip): ").strip() or ""

        except Exception as e:
            answer = f"ERROR: {e}"
            chunks, similarity, confidence = 0, 0.0, "error"
            score = 0
            diagnosis = "request failed"

        results.append({
            "id":         q["id"],
            "category":   q["category"],
            "question":   q["question"],
            "answer":     answer,
            "chunks_used": chunks,
            "top_similarity": similarity,
            "confidence": confidence,
            "score":      score,
            "diagnosis":  diagnosis
        })

        time.sleep(0.5)   # small pause between requests

    return results


def print_summary(results: list[dict]) -> None:
    """Print scored summary and averages."""
    scored = [r for r in results if isinstance(r["score"], int)]
    if not scored:
        print("\nNo scores recorded yet.")
        return

    avg = sum(r["score"] for r in scored) / len(scored)
    weak = [r for r in scored if r["score"] < 3]

    print(f"\n{'='*65}")
    print(f"RESULTS SUMMARY")
    print(f"{'='*65}")
    print(f"Questions tested: {len(results)}")
    print(f"Questions scored: {len(scored)}")
    print(f"Average score:    {avg:.2f} / 5.0")
    print(f"Questions < 3:    {len(weak)}")

    if weak:
        print(f"\n⚠️  Weak answers (score < 3) — fix these:")
        for r in weak:
            print(f"  Q{r['id']:02d} [{r['category']}] Score={r['score']}: {r['question']}")
            if r.get("diagnosis"):
                print(f"       → {r['diagnosis']}")

    # Category breakdown
    categories = {}
    for r in scored:
        cat = r["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r["score"])

    print(f"\nBy category:")
    for cat, scores in categories.items():
        avg_cat = sum(scores) / len(scores)
        print(f"  {cat:<20} avg {avg_cat:.1f} ({len(scores)} questions)")


def save_results(results: list[dict]) -> None:
    filename = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n💾 Results saved to {filename}")


if __name__ == "__main__":
    import sys
    auto = "--auto" in sys.argv   # run with: python test_rag.py --auto

    results = run_tests(TEST_QUESTIONS, auto_score=auto)
    print_summary(results)
    save_results(results)

# query.py
# Embeds a question and retrieves the top-N most similar chunks from Supabase

import os
from supabase import create_client
from dotenv import load_dotenv
from embed import embed_query

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)


def retrieve(question: str, n: int = 3, threshold: float = 0.30) -> list[dict]:
    """
    Embed the question, find n most similar chunks via cosine similarity.
    Returns list of {content, metadata, similarity} dicts.

    Threshold notes for MiniLM (scores are typically lower than ada-002):
      0.50+  → very strict, near-exact match only
      0.30–0.49 → recommended default for MiniLM
      0.15–0.29 → relaxed, use if getting 0 results
      below 0.15 → too loose, returns noise
    """
    q_embedding = embed_query(question)

    result = supabase.rpc("match_documents", {
        "query_embedding": q_embedding,
        "match_threshold": threshold,
        "match_count":     n,
    }).execute()

    return result.data


def print_results(question: str, results: list[dict]) -> None:
    print(f"\n{'='*65}")
    print(f"QUESTION: {question}")
    print(f"{'='*65}")
    if not results:
        print("⚠️  No results returned — check threshold or RLS policy")
        return
    for i, r in enumerate(results, 1):
        topic = r.get("metadata", {}).get("topic", "unknown")
        print(f"\n--- Chunk #{i}  |  Topic: {topic}  |  Similarity: {r['similarity']:.4f} ---")
        print(r["content"][:300] + ("..." if len(r["content"]) > 300 else ""))


if __name__ == "__main__":
    # Quick retrieval test
    test_q = "What services does Homes 4 Life offer?"
    results = retrieve(test_q)
    print_results(test_q, results)

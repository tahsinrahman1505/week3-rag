# store.py
# Inserts embedded chunks into Supabase documents table
# Run ONCE — re-running without clearing creates duplicates

import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")   # must be SERVICE ROLE, not anon
)


def clear_table() -> None:
    """Wipe all rows before re-ingesting. Call if re-running ingest."""
    result = supabase.table("documents").delete().neq("id", 0).execute()
    print(f"🗑  Table cleared.")


def store_embeddings(embedded_chunks: list[dict]) -> None:
    """
    Inserts all chunks + embeddings into Supabase documents table.
    Batches at 50 records to stay within Supabase request limits.
    """
    records = [
        {
            "content":   chunk["content"],
            "metadata":  chunk["metadata"],
            "embedding": chunk["embedding"],   # Supabase accepts list[float] directly
        }
        for chunk in embedded_chunks
    ]

    batch_size = 50
    total_stored = 0

    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        result = supabase.table("documents").insert(batch).execute()
        total_stored += len(batch)
        print(f"  Stored batch {i // batch_size + 1}: {len(batch)} records")

    print(f"\n✅ All {total_stored} chunks stored in Supabase")


def verify_count() -> None:
    """Quick sanity check — prints row count in documents table."""
    result = supabase.table("documents").select("id", count="exact").execute()
    print(f"📊 Rows in documents table: {result.count}")


if __name__ == "__main__":
    print("This module is imported by main.py — run main.py instead.")

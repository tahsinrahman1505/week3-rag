# main.py
# One-time ingest pipeline: load → embed → store
# Run ONCE only. Re-running duplicates chunks.
# To re-ingest: uncomment the clear_table() line below.

from embed import load_chunks, embed_chunks
from store import store_embeddings, verify_count, clear_table

if __name__ == "__main__":
    print("=" * 50)
    print("Week 3 RAG — Homes 4 Life Ingest Pipeline")
    print("=" * 50)

    # Uncomment ONLY if re-running to avoid duplicates:
    # print("Clearing existing data...")
    # clear_table()

    print("\n📂 Loading chunks...")
    chunks = load_chunks("homes4life_data.txt")
    print(f"   Found {len(chunks)} chunks")

    print("\n🔢 Generating MiniLM embeddings...")
    embedded = embed_chunks(chunks)

    print("\n🗄  Storing in Supabase...")
    store_embeddings(embedded)

    print("\n🔍 Verifying...")
    verify_count()

    print("\n🎉 Ingest complete! Run rag_server.py next.")

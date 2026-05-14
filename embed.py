# embed.py
# Loads homes4life_data.txt chunks and generates HuggingFace MiniLM-L6-v2 embeddings
# MiniLM produces 384-dim vectors (free, no API cost)

from sentence_transformers import SentenceTransformer
import json

# Load model once at module level (downloads on first run, ~90MB)
print("Loading MiniLM model...")
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
print("Model loaded.")


def load_chunks(filepath: str) -> list[str]:
    """
    Reads the knowledge base file and splits on '---' delimiters.
    Each chunk starts with 'CHUNK: <Topic>' followed by content.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read()

    chunks = [c.strip() for c in raw.split("---") if c.strip()]
    print(f"Loaded {len(chunks)} chunks from {filepath}")
    return chunks


def embed_chunks(chunks: list[str]) -> list[dict]:
    """
    Generates MiniLM embeddings for all chunks.
    Returns list of {content, embedding, metadata} dicts.
    MiniLM processes in batches efficiently — no rate limits.
    """
    print(f"Generating embeddings for {len(chunks)} chunks...")

    # Extract topic labels from CHUNK: headers for metadata
    metadatas = []
    for i, chunk in enumerate(chunks):
        lines = chunk.split("\n")
        topic = lines[0].replace("CHUNK:", "").strip() if lines[0].startswith("CHUNK:") else f"chunk_{i}"
        metadatas.append({"chunk_index": i, "topic": topic, "source": "homes4life.ae"})

    # Generate all embeddings in one batch (MiniLM is fast and free)
    embeddings = model.encode(chunks, show_progress_bar=True, batch_size=32)

    results = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        results.append({
            "content":   chunk,
            "embedding": embedding.tolist(),   # convert numpy array → list[float]
            "metadata":  metadatas[i]
        })

    print(f"✅ Generated {len(results)} embeddings (384-dim each)")
    return results


def embed_query(question: str) -> list[float]:
    """Embed a single question for retrieval. Returns list of 384 floats."""
    embedding = model.encode([question])
    return embedding[0].tolist()


if __name__ == "__main__":
    chunks = load_chunks("homes4life_data.txt")
    embedded = embed_chunks(chunks)
    print(f"\nSample chunk:")
    print(f"  Topic:     {embedded[0]['metadata']['topic']}")
    print(f"  Content:   {embedded[0]['content'][:100]}...")
    print(f"  Embedding: {len(embedded[0]['embedding'])} floats")

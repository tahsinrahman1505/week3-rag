# rag_server.py
# FastAPI RAG server for Homes 4 Life Real Estate
# Port: 8001 (avoids clash with dental-rag on 8000)
# Test via Postman: POST http://localhost:8001/ask

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from anthropic import Anthropic
import os
import time

from query import retrieve

load_dotenv()

app = FastAPI(
    title="Homes 4 Life RAG API — Dubai Real Estate Agency",
    description=(
        "Week 3 — RAG-powered Q&A for Homes 4 Life Real Estate, "
        "a Dubai-based real estate agency specialising in buying, selling, "
        "leasing, and investment advice across Dubai and Abu Dhabi."
    ),
    version="1.0.0"
)

claude = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a helpful real estate assistant for Homes 4 Life Real Estate, a Dubai-based agency.

Use the context provided below to answer the customer's question accurately and helpfully.

Rules:
- If the context contains the answer, use it directly and be specific (include prices, areas, percentages where available).
- If the context is partially relevant, use what you have and note any gaps.
- If the question is completely unrelated to real estate or Homes 4 Life, say: "I can only help with questions about Homes 4 Life and Dubai real estate."
- Keep answers concise but complete — no more than 4 sentences unless listing multiple items.
- Always be professional and helpful in tone."""


class AskRequest(BaseModel):
    question: str
    sender_id: str = "postman_test"


class AskResponse(BaseModel):
    answer: str
    chunks_used: int
    top_similarity: float
    confidence: str


@app.get("/")
def root():
    return {
        "service": "Homes 4 Life RAG API",
        "status": "running",
        "endpoints": ["/ask", "/health", "/docs"]
    }


@app.get("/health")
def health():
    return {"status": "ok", "port": 8001}


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    # Step 1: Retrieve relevant chunks
    docs = retrieve(request.question, n=3, threshold=0.30)

    chunks_used = len(docs)
    top_similarity = docs[0]["similarity"] if docs else 0.0

    if docs:
        context = "\n\n".join([
            f"[{d.get('metadata', {}).get('topic', 'Info')}]\n{d['content']}"
            for d in docs
        ])
    else:
        context = "No relevant information found in the knowledge base."

    # Step 2: Build prompt
    prompt = f"""{SYSTEM_PROMPT}

Context from Homes 4 Life knowledge base:
{context}

Customer question: {request.question}"""

    # Step 3: Call Claude with retry logic
    message = None
    for attempt in range(3):
        try:
            message = claude.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=400,
                messages=[{"role": "user", "content": prompt}]
            )
            break
        except Exception as e:
            if attempt < 2:
                time.sleep(2)
            else:
                return AskResponse(
                    answer="Sorry, I'm having trouble connecting right now. Please try again.",
                    chunks_used=chunks_used,
                    top_similarity=top_similarity,
                    confidence="error"
                )

    answer = message.content[0].text if message and message.content else "No response generated."

    # Confidence based on retrieval quality
    if top_similarity >= 0.45:
        confidence = "high"
    elif top_similarity >= 0.30:
        confidence = "medium"
    else:
        confidence = "low"

    return AskResponse(
        answer=answer,
        chunks_used=chunks_used,
        top_similarity=round(top_similarity, 4),
        confidence=confidence
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

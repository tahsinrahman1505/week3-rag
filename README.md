# Week 3 RAG — Homes 4 Life Real Estate Bot

> **Business type:** Dubai Real Estate Agency  
> **Website:** homes4life.ae  
> **Speciality:** Buying, selling, leasing, investment advice — residential & commercial properties in Dubai and Abu Dhabi

**Stack:** FastAPI (port 8001) → HuggingFace MiniLM → Supabase pgvector → Claude Haiku → Postman

---

## What I Built

A production-style RAG API for **Homes 4 Life Real Estate**, a mid-size Dubai agency. The bot answers real customer questions about the agency's services, property prices, fees, areas, and investment advice — all grounded in the agency's actual knowledge base.

**Pipeline:**
```
Question → MiniLM embed → Supabase cosine search → top 3 chunks → Claude Haiku → Answer
```

---

## Project Structure

```
week3-rag/
├── homes4life_data.txt    # Knowledge base — 20 chunks from homes4life.ae
├── embed.py               # HuggingFace MiniLM-L6-v2 embedding pipeline
├── store.py               # Supabase pgvector storage
├── query.py               # Retrieval function (cosine similarity)
├── main.py                # One-time ingest orchestrator
├── rag_server.py          # FastAPI server on port 8001
├── test_rag.py            # 25-question test suite with scoring
├── supabase_setup.sql     # Run once in Supabase SQL editor
├── .env.example           # Copy to .env and fill in keys
└── README.md
```

---

## Setup

### 1. Environment

```bash
cd ~/week3-rag
python -m venv venv
source venv/bin/activate
pip install fastapi uvicorn anthropic supabase python-dotenv sentence-transformers
```

### 2. Supabase

- Create a new Supabase project (separate from dental-rag)
- Open SQL Editor → paste and run `supabase_setup.sql`
- Copy your project URL and SERVICE ROLE key

### 3. Environment Variables

```bash
cp .env.example .env
# Fill in ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
```

### 4. Ingest Data (run once)

```bash
python main.py
```

Expected output: 20 chunks stored in Supabase.

### 5. Start the Server

```bash
uvicorn rag_server:app --host 0.0.0.0 --port 8001
```

---

## Testing via Postman

**POST** `http://localhost:8001/ask`

Headers: `Content-Type: application/json`

Body:
```json
{
  "question": "What services does Homes 4 Life offer?",
  "sender_id": "postman_test"
}
```

Response:
```json
{
  "answer": "Homes 4 Life offers...",
  "chunks_used": 3,
  "top_similarity": 0.5821,
  "confidence": "high"
}
```

Other endpoints:
- `GET /` — service info
- `GET /health` — health check
- `GET /docs` — FastAPI auto-generated docs

---

## Run the 25-Question Test Suite

**Interactive (with scoring):**
```bash
python test_rag.py
```

**Auto-run (no scoring prompts):**
```bash
python test_rag.py --auto
```

Results are saved to `test_results_YYYYMMDD_HHMMSS.json`.

---

## Knowledge Base

Source: [homes4life.ae](https://homes4life.ae) — manually compiled 20 chunks covering:
- About the agency, licensing, awards
- Services: buying, selling, leasing, mortgages, property management
- Fees: DLD transfer fee (4%), agency commission (2% buying / 5% renting), Ejari (AED 220–620)
- Areas: Dubai South, JVC, Downtown, Marina, Business Bay, Dubai Hills + 10 more
- Property prices: Dubai South studios from AED 400K, 1BR AED 550K–750K
- Rental yields: 7%–10% general, 7.5%–9.5% in Dubai South
- Foreign buyers: freehold zones, no property tax, Golden Visa at AED 2M+

---

## Week 3 Review

**Average accuracy score:** ___ / 5.0 (fill in after testing)

**What broke most often:**
_Write here after running test suite_

**3 things I'd improve next:**
1. Add more granular pricing data per neighbourhood
2. Add conversation history / multi-turn support
3. Expand knowledge base with developer-specific payment plans

---

*Week 3 deliverable — May 2026*

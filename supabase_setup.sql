-- ============================================================
-- Week 3 RAG — Supabase Setup
-- Run this ONCE in your NEW Supabase project's SQL Editor
-- ============================================================

-- Step 1: Enable pgvector extension
create extension if not exists vector;

-- Step 2: Create the documents table
-- Note: MiniLM-L6-v2 produces 384-dimensional vectors (NOT 1536 like ada-002)
create table if not exists documents (
    id        bigserial primary key,
    content   text,
    metadata  jsonb,
    embedding vector(384)
);

-- Step 3: Create the similarity search RPC function
create or replace function match_documents (
    query_embedding  vector(384),
    match_threshold  float,
    match_count      int
)
returns table (
    id          bigint,
    content     text,
    metadata    jsonb,
    similarity  float
)
language sql stable as $$
    select
        id,
        content,
        metadata,
        1 - (embedding <=> query_embedding) as similarity
    from documents
    where 1 - (embedding <=> query_embedding) > match_threshold
    order by similarity desc
    limit match_count;
$$;

-- Step 4: Enable RLS and add permissive policy (required or all queries return empty)
alter table documents enable row level security;

create policy "allow_all" on documents
    for all using (true);

-- Verify setup
select 'Setup complete. Table and function ready.' as status;

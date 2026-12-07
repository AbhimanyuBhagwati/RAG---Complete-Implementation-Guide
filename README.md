# FilingNectar: AI Q&A over SEC 10-K Filings

A retrieval-augmented generation (RAG) system that answers questions about SEC 10-K annual reports, with cited sources. It runs fully on your own machine: local embeddings, a local reranker and a local LLM via Ollama. It needs no paid API.

> *"What was Apple's total revenue in 2023?"* · *"Compare Microsoft and Google's cloud revenue growth"* · *"What are Tesla's main risk factors?"*

## Highlights

- **Corpus:** 74 10-K filings from 18 S&P 500 companies (tech, auto, finance, retail, healthcare), split into about 9,300 chunks that keep their section labels
- **Hybrid retrieval:** semantic search (ChromaDB) combined with BM25 keyword search at a 70/30 weighting
- **Metadata filtering:** reads the company and year from the question and filters on them *before* searching, so answers don't mix up companies
- **Reranking:** a cross-encoder narrows the top 20 results to the 5 most relevant, giving extra weight to narrative sections (such as MD&A) for narrative questions
- **Query expansion:** adds financial synonyms (revenue → net sales, profit → net income, …) to improve recall
- **Local LLM answers:** Qwen2.5-7B-Instruct via Ollama, with source citations and streaming
- **Query cache:** an in-memory cache with expiry and size limits, so repeated questions are answered instantly
- **Full stack:** a FastAPI backend and a Next.js/TypeScript frontend

## Architecture

```
SEC EDGAR ──► HTML extraction ──► Cleaning ──► Section-aware chunking (≤1000 tokens, 200 overlap)
                                                         │
                                                         ▼
                                     EmbeddingGemma-300m ──► ChromaDB
                                                         │
User question ──► Company/year extraction ──► Query expansion
                                                         │
                         ┌───────────────────────────────┴───────────────┐
                         ▼                                               ▼
                 Semantic search (0.7)                          BM25 search (0.3)
                         └──────────────► Hybrid merge (top 20) ◄────────┘
                                                         │
                                          Cross-encoder rerank (top 5)
                                                         │
                                  Qwen2.5-7B (Ollama) ──► Answer + citations
                                                         │
                                         FastAPI ◄──► Next.js UI
```

## Tech stack

| Layer | Tools |
|---|---|
| Processing | BeautifulSoup, trafilatura, lxml, tiktoken |
| Embeddings | `google/embeddinggemma-300m` (sentence-transformers, Apple MPS) |
| Vector store | ChromaDB |
| Retrieval | rank-bm25, `ibm-granite/granite-embedding-reranker-english-r2` |
| LLM | Ollama · `qwen2.5:7b-instruct` |
| API | FastAPI, Pydantic, Uvicorn |
| Frontend | Next.js, React 19, TypeScript, Tailwind CSS, Radix UI, TanStack Query |

## Project structure

```
├── main.py                     # Downloads 10-K filings from SEC EDGAR
├── scripts/
│   ├── process_filings.py      # HTML → cleaned sections → chunks
│   ├── create_embeddings.py    # Chunks → embeddings → ChromaDB
│   └── test_*.py               # Retrieval, RAG and caching checks
├── src/
│   ├── processing/             # HTML extractor, cleaner, table extractor, chunker
│   ├── embeddings/             # Local embedding model
│   ├── vector_store/           # ChromaDB wrapper
│   ├── retrieval/              # Hybrid retriever, reranker, query expander, cache
│   ├── llm/                    # Ollama client, prompts, RAG pipeline
│   ├── api/                    # FastAPI app, routes, schemas
│   └── config/settings.py      # All tunable settings (env-overridable)
└── securities-ai-frontend/     # Next.js web app
```

## Getting started

**Requirements:** Python 3.11+, Node.js 18+, and [Ollama](https://ollama.com).

### 1. Install

```bash
git clone https://github.com/AbhimanyuBhagwati/RAG---Complete-Implementation-Guide.git
cd RAG---Complete-Implementation-Guide
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:7b-instruct
```

### 2. Build the data

The `data/` directory is not in the repo, so you build it locally. SEC requires a real contact in the User-Agent: edit `HEADERS` in `main.py` before downloading.

```bash
python main.py                         # download filings → data/sec_filings/
python scripts/process_filings.py      # extract and chunk → data/chunks/
python scripts/create_embeddings.py    # embed → data/chroma_db/
```

### 3. Run the API

```bash
python -m src.api.main
```

The API runs at http://localhost:8000, with interactive docs at http://localhost:8000/docs.

### 4. Run the frontend

```bash
cd securities-ai-frontend
npm install
npm run dev
```

Open http://localhost:3000. To use a different backend, set `NEXT_PUBLIC_API_URL`.

## API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/query` | Answer a question with cited sources |
| `POST` | `/query/stream` | Stream the answer as it is generated |
| `POST` | `/query/search` | Retrieval only (no LLM) |
| `GET` | `/metadata/companies` | Companies in the index |
| `GET` | `/metadata/years` | Years available |
| `GET` | `/metadata/stats` | Index statistics |
| `GET` | `/metadata/company/{ticker}` | Details for one company |
| `GET` | `/health`, `/health/detailed` | Health checks |

Example:

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What was Apple'\''s total revenue in 2023?", "filter_ticker": "AAPL", "top_k": 5}'
```

## Configuration

All settings are in [`src/config/settings.py`](src/config/settings.py), and you can override any of them with environment variables or a `.env` file. Examples: `LLM_MODEL`, `EMBEDDING_DEVICE` (`mps` / `cuda` / `cpu`), `TOP_K_RETRIEVAL`, `TOP_K_RERANK`, `SEMANTIC_WEIGHT`, `BM25_WEIGHT`, `CHUNK_SIZE`.

## Companies covered

AAPL, GOOGL, MSFT, AMZN, META, NVDA, TSLA, F, GM, JPM, GS, V, WMT, TGT, COST, PFE, JNJ, UNH

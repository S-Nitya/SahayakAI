# SahayakAI 2.0

Ask questions about group life insurance PDFs, open the passages behind each answer and compare two policies across coverage, eligibility, exclusions and benefits.

[**Try the SahayakAI 2.0 live demo**](https://sahayak-ai.ankit-sharma-5649.chatgpt.site/) · [Open two sample policies](https://sahayak-ai.ankit-sharma-5649.chatgpt.site/?view=documents&sample=1)

The public demo runs in your browser. Ask a question, open the cited PDF page or compare two policies. PDFs and chats stay in this browser and are removed when you clear site data. The demo uses extractive search with optional MiniLM reranking.

The FastAPI and ChromaDB instructions below describe the separate full-stack version. Use synthetic or approved documents during testing. This tool cannot determine entitlement or replace an insurer's decision.

## What runs where

```mermaid
flowchart TD
  Web[Next.js and React] --> API[FastAPI]
  API --> Files[Private PDF files and SQLite]
  API --> Ingest[PyMuPDF and page-aware chunking]
  Ingest --> MiniLM[MiniLM embeddings]
  MiniLM --> Chroma[(Persistent ChromaDB)]
  API --> Rewrite[Follow-up expansion]
  Rewrite --> Search[Document-scoped retrieval]
  Chroma --> Search
  Search --> Rank[CrossEncoder]
  Rank --> Generation[OpenAI or source passages]
  Generation --> Evidence[Validated citations]
  Evidence --> Web
```

The TypeScript client uses Tailwind, a locally maintained shadcn-style Button and Lucide icons. The backend runs the models on CPU. One persistent directory holds SQLite records, PDFs named by random ID and Chroma vectors. There is no hosted database account requirement. Use one API process and one persistent volume.

- **Ingestion** keeps page numbers, filenames and section headings. The tokenizer splits long sentences. Limits are 10 MiB, 100 pages, 300,000 extracted characters and 1,200 chunks per file. OCR is outside this version.
- **Search** expands short or referential questions using up to two recent questions. Normalized all-MiniLM-L6-v2 embeddings retrieve up to ten candidates per selected document. A bounded five-minute semantic cache reuses candidates for similar questions with matching document sets and numeric terms. The ms-marco-MiniLM-L-6-v2 CrossEncoder scores each new query. Up to four passages above the configured cutoff enter generation.
- **Answers** use literal source excerpts by default. Setting both OpenAI variables enables generation. Questions, rewritten context and retrieved passages then leave the server for processing. Obtain consent before enabling it. The model receives no tools. The service validates excerpt identifiers, quote membership and numeric support. This does not prove that every statement follows from its citation. Invalid evidence or weak retrieval produces an insufficient-evidence response. Provider failures fall back to labelled excerpts.
- **Privacy** uses a random 256-bit bearer key saved in local browser storage. The API stores its digest. Other browsers cannot recover it. Clearing site data loses access and does not delete server data. Delete policies before abandoning a workspace. Deleting a policy also removes conversations referencing it. Never send the key in URLs or logs.

## Repository

| Path | Contents |
| --- | --- |
| frontend/app, components, lib | Landing page, dashboard, library, chat, comparison, evidence viewer and REST client |
| backend/app/rag | PDF processing, embeddings, Chroma, reranking, generation and citations |
| backend/app/api, database, core, schemas | HTTP routes, SQLite, access control and validation |
| backend/tests | Synthetic PDFs and API tests |
| evaluation | Labelled synthetic policy and comparison runner |
| notebooks | Original research notebooks with cell outputs cleared. Old local inputs are intentionally excluded. |
| docs | Deployment and release checks |

## Local setup

With Docker Compose on Linux x86-64, run `docker compose up --build` from the repository root and open [the app](http://localhost:3000). This runs in extractive mode without cloud accounts or API keys. It requires an initial network connection for dependencies and models. The named volume preserves your workspace between restarts. Use `docker compose down` to stop without deleting the volume.

### Manual setup

Use Linux x86-64, Python 3.12 and Node 22 or 24. CPU PyTorch is pinned for Linux. For other platforms install the compatible PyTorch wheel and adjust the CPU pin. Allow network access on first model load.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
python -m pytest -q
uvicorn app.main:app --port 8000 --workers 1
```

In another terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

Open [the workspace](http://localhost:3000/documents) and [interactive API docs](http://localhost:8000/docs). Upload two text PDFs, ask about premiums, select a source page and try a follow-up. The citation viewer depends on browser PDF support. A new-tab link is also available.

### Configuration

Use shell variables for the API and frontend/.env.local for Next.js. The example file is a template, not an automatically loaded backend file.

| Variable | Use |
| --- | --- |
| DATA_DIR | Writable durable path, default .data relative to API working directory |
| FRONTEND_ORIGIN | Comma-separated exact origins, default http://localhost:3000 |
| MIN_SCORE | Minimum CrossEncoder logit, default 0. Tune on labelled policies. |
| OPENAI_API_KEY, OPENAI_MODEL | Optional server-only key and Chat Completions model supporting JSON output |
| PRELOAD | Set to 1 to load both models before readiness |
| NEXT_PUBLIC_API_URL | Browser-reachable HTTPS API origin, no trailing slash. Rebuild Next.js when it changes. |

## API

All routes except health require an Authorization header containing Bearer followed by a space and 64 lowercase hexadecimal characters. Generate a new high-entropy key for each client. Never reuse example credentials. POST requests require Content-Length. JSON errors expose an error object with status and message.

| Method | Path | Input or output |
| --- | --- | --- |
| GET | /health | Storage connectivity and answer mode |
| POST | /documents/upload | Multipart field file. Returns 201 after indexing. |
| GET | /documents | Workspace policies |
| GET | /documents/{id} | Policy metadata |
| GET | /documents/{id}/pdf | Original PDF bytes |
| DELETE | /documents/{id} | Delete policy, index entries and associated conversations |
| POST | /conversations | documents array of one to four IDs |
| GET | /conversations | Workspace history |
| GET | /conversations/{id} | Messages, source excerpts and feedback |
| POST | /query | documents, question and optional conversation_id. Returns answer, mode, citations, message id and conversation_id. |
| POST | /compare | documents array of exactly two distinct IDs. Four paired evidence groups. |
| POST | /feedback | message_id and helpful boolean |

## Evaluation

From the repository root with the backend environment active run:

```bash
python evaluation/evaluate.py
```

This creates a temporary synthetic 25-page policy and tests 25 direct questions and 25 follow-ups against vector retrieval, reranking and reranking with rewriting. No OpenAI calls are made. Recall@3 and MRR@10 use the labelled page. Correct citation counts any cited gold page. Verbatim faithfulness measures exact excerpt containment among answered questions, not factual correctness. Relevance is the cosine similarity of the contextual question and returned passage. Latency excludes startup, indexing and metric calculation. Thresholds differ for cosine and reranker scores. Synthetic results cannot establish production accuracy.

See [deployment checks](docs/deployment.md).


## Local benchmark results

CPU run with the MiniLM embedding model and MS MARCO cross-encoder through Sentence Transformers, ChromaDB and extractive answers. The runner processed 50 synthetic questions per configuration in a shared development environment. These timings include CPU contention. OpenAI output quality was not measured.

| Method | Recall@3 | MRR@10 | Gold page cited | Answered | Verbatim faithfulness | Answer relevance | Median ms | Mean ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vector | 88% | 0.823 | 82% | 96% | 100% | 0.635 | 41 | 63 |
| Vector + reranking | 92% | 0.874 | 58% | 60% | 100% | 0.704 | 388 | 2092 |
| Vector + reranking + rewriting | 100% | 1.000 | 94% | 94% | 100% | 0.719 | 2330 | 3088 |


[Raw results](evaluation/results/benchmark.json). Retrieval metrics use ranked passages before cutoff. The answer and citation columns include the cutoff. Extractive answers copy source passages, so exact containment is expected and cannot establish semantic faithfulness. Follow-ups share the gold page with the preceding question. Test cross-topic follow-ups, unanswerable questions and real variations of policy wording before generalising.

## Screenshots

![SahayakAI landing page in Chromium](docs/home.png)

[Document library](docs/library.png) · [Policy comparison](docs/compare.png)

![Page two citation and contextual follow-up on synthetic group life cover](docs/chat.png)

## Verification

The local production build and all seven backend tests passed. Chromium exercised two synthetic uploads, page 2 citation navigation, feedback, a follow-up, conversation reload, comparison and both deletions at mobile width. The dependent premium was $1.46 in the test PDF and both questions returned that passage. For comparison, eligibility and benefits had citations and absent coverage amounts and exclusions returned insufficient evidence.

The browser run used preloaded CPU models and extractive mode. Live OpenAI generation, Docker Compose and hosting the Python backend still need verification. Enable PRELOAD=1 for a server that should be ready before accepting uploads.

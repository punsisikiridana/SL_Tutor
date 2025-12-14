---
title: "SL Tutor – Hugging Face Deployments (English & Sinhala)"
author: "Punsisi Bandara Kiridana"
date: "09/09/2025"
---

### Abstract

This report documents the SL Tutor Hugging Face deployments for Grade 11 Science (English and Sinhala). It focuses on technical design, infrastructure decisions, model/retrieval configuration, operational characteristics, and research-oriented considerations (evaluation, risks, and future work). Differences between the English (`Hugging_Face_Deployment/sl_tutor`) and Sinhala (`Hugging_Face_Deployment_Sinhala/sl_tutor_sinhala`) deployments are highlighted.

### 1. System Overview

- **Objective**: Provide curriculum-aligned answers to student questions using RAG over textbook PDFs and a hosted LLM.
- **Core Components**:
  - **Data layer**: PDF textbooks ingested and embedded into a Chroma vector store.
  - **RAG**: Retrieve semantically similar chunks (cosine similarity over normalized embeddings) and synthesize answers with an instruction-tuned LLM.
  - **LLM**: Hosted via Together AI (default: `meta-llama/Llama-3.3-70B-Instruct-Turbo-Free`). Optional local `ctransformers` for offline.
  - **Translation**: Sinhala <-> English via `deep-translator` GoogleTranslator to ensure query/answer coverage.
  - **Serving**: FastAPI (API) and Gradio ChatInterface (UI) deployed as Hugging Face Spaces.

### 2. Deployment Layout (Relevant)

```
Hugging_Face_Deployment/
  sl_tutor/
    app.py
    README.md (HF Space metadata)
    requirements.txt
    utils/
      build_rag.py
      inference.py
      llm.py
    vectorestore/ (persisted Chroma DB)

Hugging_Face_Deployment_Sinhala/
  sl_tutor_sinhala/
    app.py
    README.md (HF Space metadata)
    requirements.txt
    utils/
      build_rag.py
      inference.py
      llm.py
    vectorestore/ (persisted Chroma DB)
```

### 3. Data and Vector Store

- **Sources**: PDF files under `source_data/` (e.g., Grade 11 Science Part I/II). Path configured via `SOURCE_DATA` env var.
- **Embedding model**: `HuggingFaceBgeEmbeddings` (LangChain Community) with normalization enabled (cosine similarity-ready). Exact model name is injected via `EMBED_MODEL` for reproducibility and swapability.
- **Chunking**: `TokenTextSplitter(chunk_size=500, chunk_overlap=0)`.
- **Vector DB**: `Chroma` persisted at `VECTOR_STORE` path (e.g., `vectorestore/` containing `chroma.sqlite3` and HNSW files).
- **Population**: See `utils/build_rag.py` → class `RAG` methods `populate_vector_db`, `load_vector_db`, `get_retriever`.

Index build is executed out-of-band and persisted to `vectorestore/` for deterministic startup times in Spaces.

### 4. RAG Pipeline

Processing stages:

- Input normalization and language handling: Sinhala queries are translated to English for retrieval/generation; answers are translated back to Sinhala for the Sinhala deployment.
- Retriever: Chroma retriever backed by normalized BGE embeddings. Token-level chunking (size 500, overlap 0) is used to control context granularity and reduce redundancy.
- Prompting: A concise system prompt instructs the model to ground answers in retrieved context. Minimal prompt entropy is used for determinism.
- Generation: Together AI hosted model returns the final answer string which is post-processed (translation in Sinhala deployment).

Notes:
- The retrieval chain is implemented with LangChain Runnables for modularity and isolation of context construction.
- Normalized embeddings imply cosine similarity is a direct dot-product; this simplifies retrieval semantics and improves stability across updates.

### 5. LLM Configuration

Code reference: `utils/llm.py`.

- Hosted (Together AI):
  - Default: `meta-llama/Llama-3.3-70B-Instruct-Turbo-Free`.
  - Tunables (Sinhala deployment exposes via env): `TOGETHER_MODEL`, `TOGETHER_TEMPERATURE` (default 0.2), `TOGETHER_MAX_TOKENS` (default 512), `TOGETHER_TOP_P` (default 0.95).
  - Authentication: `TOGETHER_API_KEY` as secret variable in Space.
- Local (optional): `CTransformers` with `MODEL_PATH` and strict decoding params for reproducibility (max_new_tokens 4096, temperature 0.0, context_length 4096).

Rationale: Hosted LLM externalizes compute and reduces HF Space resource pressure; strict decoding lowers variance for evaluation.

### 6. Interfaces (API and UI)

- FastAPI: Programmatic inference via `POST /` with a JSON body `{prompt: str}`; returns a single-field response containing the generated text. Designed for future multi-client integrations and automated evaluations.
- Gradio: Operator- and user-facing chat UI with curated examples. Sinhala deployment localizes all surface text to Sinhala. Caching disabled to avoid stale retrieval results during dataset evolution.

Hugging Face Space metadata (`README.md` in each Space) declares:

```yaml
sdk: gradio
app_file: app.py
license: mit
```

### 7. Configuration and Environment

- Data/Vectorization:
  - `SOURCE_DATA`: directory path containing PDFs to index.
  - `EMBED_MODEL`: e.g., a BGE embedding model name on Hugging Face.
  - `VECTOR_STORE`: directory for persisted Chroma DB.
- LLM (Together AI):
  - `TOGETHER_API_KEY`: API key.
  - `TOGETHER_MODEL`, `TOGETHER_TEMPERATURE`, `TOGETHER_MAX_TOKENS`, `TOGETHER_TOP_P` (Sinhala Space defaulted).
- Local model (optional):
  - `MODEL_PATH`: path to a local GGUF model for `ctransformers`.

Reproducibility: All tunables are parameterized via env variables to allow controlled experiments and ablations without code edits (see Section 12).

### 8. Dependencies and Reproducibility

See `requirements.txt` in each Space.

- Common: `torch`, `transformers`, `gradio`, `fastapi`, `uvicorn`, `python-dotenv`, `langchain`, `chromadb`, `pypdf`, `sentence_transformers`, `tiktoken`, `together`, `langchain-together`, `langchain_community`, `googletrans`/`deep-translator`.
- Sinhala Space pins (`langchain==0.2.17`, `chromadb==0.5.23`, `sentence_transformers==2.2.2`, `huggingface_hub==0.17.3`) to minimize resolver drift and ensure build determinism in HF.

Build determinism: Persisted `vectorestore/` and pinned versions allow repeatable inference across deployments.

### 9. Deployment (Hugging Face Spaces)

1. Create two Spaces (Gradio SDK): English and Sinhala.
2. Upload the respective directories (`sl_tutor` and `sl_tutor_sinhala`).
3. Set environment variables in each Space (Section 7).
4. Ensure `vectorestore/` exists in each Space (pre-built locally and uploaded, or run an init job that calls `RAG().populate_vector_db()`).
5. On build, the UI launches. Optional: mount Gradio into FastAPI for single-process routing if API and UI must share middleware.

Local run (developer):

```bash
python app.py
# or explicitly:
gradio app.py
```

### 10. Operational Characteristics

- Latency budget: Request path includes translation (Sinh->Eng), retrieval, LLM generation, translation (Eng->Sinh). Dominant cost is LLM generation; retrieval is sub-100 ms once the DB is warm in-process.
- Throughput and concurrency: Gradio sessions are serialized per Space worker; scale via HF Space hardware tier or externalize the API and run multiple replicas.
- Cost control: Bound `max_tokens`; keep temperature low for deterministic grading. Prefer efficient rerankers over increasing k.
- Vector DB maintenance: Rebuild when PDFs change; ensure `vectorestore/` is updated atomically to prevent mixed-index states.
- Telemetry: Sinhala deployment reduces Chroma telemetry; for privacy-sensitive runs, disable request logging at the app layer.
- Internationalization: The translation pivot may introduce artifacts; consider multilingual embeddings and bilingual prompts as alternatives.

### 11. Security and Privacy

- Prefer HF Space secrets for API keys. Never commit keys to version control.
- PDFs may contain copyrighted material; ensure rights for distribution.
- Consider PII risks in user prompts; avoid logging sensitive inputs/outputs.

### 12. Evaluation Plan, Limitations, and Future Work

Evaluation (research focus):
- Retrieval quality: Construct Q/A sets from the textbook and measure top-k recall and MRR on the retriever.
- Faithfulness: Human or LLM-as-judge on groundedness to retrieved excerpts; add citation spans.
- Fluency (Sinhala): BLEU/COMET vs curated references; human preference tests for correctness/clarity.
- Latency: p50/p95 end-to-end latency; cost per query under different `max_tokens`.

- Prompting: Current prompt is minimal; add instruction templates and enforce citation format to reduce hallucination.
- Grounding: Return document metadata and highlight spans for transparent attribution.
- Retrieval: Add reranking (e.g., cross-encoder) and hybrid lexical+semantic retrieval for robustness.
- Safety: Integrate content filters, age-appropriate responses, and refusal criteria.
- Language: Evaluate native Sinhala LLMs and multilingual embeddings to reduce translation artifacts.

### 13. Project State and Next Steps (Progress Update)

Completed to date:
- Dual Spaces (English and Sinhala) with shared RAG core and localized UI.
- Deterministic vector store build and persistence for reproducible deployments.
- Hosted LLM integration via Together AI with configurable decoding parameters.
- Sinhala translation layer integrated in both query and answer paths.

Next milestones (technical):
- Add citation-aware prompting and UI display of sources.
- Introduce reranking and evaluate retrieval metrics on curated test sets.
- Instrument latency and cost telemetry; run controlled decoding ablations.
- Evaluate multilingual embeddings vs pivot-translation pipeline.

Quick references:
- Vector build: `utils/build_rag.py::RAG.populate_vector_db`
- Retriever: `utils/build_rag.py::RAG.get_retriever`
- Inference: `utils/inference.py::predict_rag`
- Entrypoint: `app.py`



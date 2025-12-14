<!-- 3baae44b-a6a6-4509-8b5b-0dba4ed3f205 f2f6dfc9-f105-4641-a54e-a7f5da08be82 -->
# MSc Research: Advanced RAG for Low-Resource Language Education

## Timeline: 8 Weeks (2 Months)

### MONTH 1: EXPERIMENTATION & STATISTICS (Weeks 1-6)

## Week 1-2: Foundation & Baseline Experiments

**Setup experiment tracking infrastructure**

- Integrate MLflow for experiment tracking (`Enhanced_SL_Tutor/experiments/`)
- Create evaluation dataset from textbooks (Q&A pairs, 50-100 questions per textbook)
- Set up automated metric collection pipeline
- Configure Together.ai API with model rotation system

**Baseline measurements** (Current HuggingFace deployment)

- Document current system performance (latency, accuracy, retrieval quality)
- Create reproducible test set from Grade 11 Science textbooks
- Metrics: Precision@K, Recall@K, MRR, BLEU, ROUGE, response time
- Save baseline statistics for comparison

**File changes:**

- Create `Enhanced_SL_Tutor/experiments/experiment_tracker.py` (MLflow integration)
- Create `Enhanced_SL_Tutor/data/test_datasets/science_g11_qa.json` (evaluation dataset)
- Create `Enhanced_SL_Tutor/experiments/baseline_runner.py`

---

## Week 3: Experiment Set A - Embedding Models & Retrieval

**Embedding model comparison** (6-8 models to test)

- BGE variants: `BAAI/bge-large-en-v1.5`, `BAAI/bge-base-en-v1.5`, `BAAI/bge-small-en-v1.5`
- E5 models: `intfloat/e5-large-v2`, `intfloat/e5-base-v2`
- Multilingual: `intfloat/multilingual-e5-large`, `sentence-transformers/paraphrase-multilingual-mpnet-base-v2`
- Sinhala-specific: Research and test any available Sinhala embeddings

**Retrieval strategy comparison**

- Pure semantic (current baseline)
- Pure lexical (BM25 implementation)
- Hybrid (RRF fusion, weighted fusion, linear combination)
- With cross-encoder reranking (`cross-encoder/ms-marco-MiniLM-L-6-v2`)

**Implementation:**

- Extend `Enhanced_SL_Tutor/retrieval/hybrid_retriever.py` with BM25
- Create experiment configs for each combination
- Run automated evaluation, collect metrics to CSV/JSON

**Statistics to collect:** Precision@1,3,5, Recall@1,3,5, MRR, NDCG@5, latency per retrieval

---

## Week 4: Experiment Set B - Chunking & PDF Parsing

**Chunking strategy comparison**

- Token-based: 256, 512, 1024 tokens (with 0%, 10%, 20% overlap)
- Semantic chunking (using sentence embeddings)
- Hierarchical chunking (sections → subsections → paragraphs)
- Content-aware (preserving equations, tables, diagrams)

**PDF parsing comparison**

- Current: PyPDF (`pypdf`)
- PDF to Tree framework (implement or use library like `pdf2tree`, `docling`)
- PyMuPDF (`fitz`) for better image/diagram extraction
- Compare: text extraction quality, equation preservation, diagram metadata

**Implementation:**

- Create `Enhanced_SL_Tutor/utils/pdf_parsers.py` (multiple parser implementations)
- Extend `Enhanced_SL_Tutor/retrieval/enhanced_chunking.py` with all strategies
- Create chunking experiment suite

**Statistics to collect:** Retrieval quality per chunking method, text extraction accuracy, processing time, chunk coherence scores

---

## Week 5: Experiment Set C - LLM Models & Prompting

**LLM model comparison** (Together.ai has 50+ models, test 8-10 key ones)

Free tier models to test:

- `meta-llama/Llama-3.3-70B-Instruct-Turbo-Free` (baseline)
- `meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo`
- `mistralai/Mistral-7B-Instruct-v0.3`
- `Qwen/Qwen2.5-7B-Instruct-Turbo`

Paid tier models ($20 budget):

- `meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo`
- `meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo` (limited tests)
- `Qwen/QwQ-32B-Preview`
- Multilingual models for direct Sinhala testing

**Automatic Prompt Engineering (APE)**

- Implement APE framework to generate optimal prompts
- Test 5-10 prompt variations per model
- Compare manual prompts vs APE-generated prompts
- Include citation-enforcing prompts

**Implementation:**

- Create `Enhanced_SL_Tutor/models/llm_manager.py` (multi-model support)
- Create `Enhanced_SL_Tutor/experiments/ape_optimizer.py` (APE implementation)
- Create prompt templates library

**Statistics to collect:** BLEU, ROUGE-L, BERTScore, factual accuracy, citation quality, cost per query, latency

---

## Week 6: Experiment Set D - Sinhala-Specific Techniques

**Translation vs Native approach**

- Current: Google Translate (Sinhala → English → Sinhala)
- Alternative translators: DeepL, IndicTrans2
- Native Sinhala models (if available on Together.ai or HuggingFace)
- Multilingual models without translation

**AdaptLLM framework evaluation**

- Research AdaptLLM implementation for Sinhala
- Fine-tune small model (Llama-3.1-8B or Mistral-7B) on Sinhala data if budget allows
- Compare: pretrained vs adapted vs fine-tuned

**Cross-lingual embeddings**

- Test multilingual embeddings for direct Sinhala retrieval
- Compare retrieval quality: translated vs direct

**Implementation:**

- Create `Enhanced_SL_Tutor/utils/translation_manager.py` (multiple translators)
- Create `Enhanced_SL_Tutor/experiments/sinhala_experiments.py`
- Document AdaptLLM approach (may be theoretical if GPU budget limited)

**Statistics to collect:** Sinhala BLEU, translation accuracy, native vs translated performance, latency overhead

---

### MONTH 2: PRODUCTION APPLICATION (Weeks 7-8)

## Week 7: Production Backend & Model Optimization

**Select best configuration from experiments**

- Analyze all experiment results
- Select: best embedding model, chunking strategy, retrieval method, LLM, prompt template
- Create optimized production config

**Backend implementation**

- FastAPI backend with selected configuration
- Implement source attribution (page numbers, sections, confidence scores)
- Add diagram/image metadata extraction and serving
- API endpoints: `/chat`, `/health`, `/sources`, `/feedback`
- WebSocket support for streaming responses

**Model optimization (if needed for offline version prep)**

- Explore Minitron pruning/distillation (document approach)
- Model quantization (GGUF format for local deployment)
- Create smaller model variant for offline use

**File structure:**

```
production_app/
├── backend/
│   ├── api/
│   │   ├── routes.py
│   │   ├── websocket.py
│   │   └── models.py (Pydantic schemas)
│   ├── core/
│   │   ├── rag_engine.py (optimized RAG using best config)
│   │   ├── source_manager.py (citation & attribution)
│   │   └── image_handler.py (diagram extraction)
│   └── main.py
```

**Statistics consolidation:**

- Generate comparison tables and charts
- Create LaTeX tables for thesis
- Prepare statistical significance tests

---

## Week 8: Production Frontend & Deployment

**React frontend development**

- Modern React app with TypeScript
- Components: Chat interface, source panel, image viewer
- Features:
  - Real-time chat with streaming responses
  - Source citations with page references
  - Diagram/image display from textbook
  - Language toggle (English/Sinhala)
  - Export conversation
  - Feedback mechanism

**Technology stack:**

- React 18 + TypeScript
- TailwindCSS or Material-UI for styling
- React Query for API state management
- Zustand for local state
- Markdown rendering for formatted responses

**Deployment options:**

- Dockerize application (backend + frontend)
- Deploy to cloud (Railway, Render, or HuggingFace Spaces)
- Create deployment documentation

**Offline version (basic)**

- Package Python backend with embedded model (GGUF quantized)
- Electron wrapper for desktop app OR
- Docker compose for local deployment
- Installation guide for students

**File structure:**

```
production_app/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── SourcePanel.tsx
│   │   │   ├── ImageViewer.tsx
│   │   │   └── LanguageToggle.tsx
│   │   ├── api/
│   │   │   └── ragClient.ts
│   │   ├── stores/
│   │   │   └── chatStore.ts
│   │   └── App.tsx
│   ├── package.json
│   └── tailwind.config.js
├── docker-compose.yml
└── README.md
```

---

## Deliverables Summary

### Research Outputs (for thesis)

1. **Experiment results** (CSV/JSON files with all metrics)
2. **Comparison tables** (embedding models, LLMs, retrieval methods, chunking)
3. **Statistical analysis** (significance tests, confidence intervals)
4. **Visualizations** (charts comparing techniques)
5. **Research findings document** (best practices identified)

### Software Deliverables

1. **Production chatbot** (React + FastAPI)
2. **Offline installer** (packaged application)
3. **API documentation** (OpenAPI/Swagger)
4. **User guide** (for students)
5. **Deployment guide** (for institutions)

---

## Key Integration Points

**Leverage existing Enhanced_SL_Tutor:**

- Multi-agent architecture → Use as foundation
- Configuration system → Extend for experiments
- Evaluation framework → Complete implementation
- Legacy integration → Connect to current HuggingFace deployments

**Preserve from HuggingFace deployments:**

- Existing vector stores (reuse as baseline)
- Working translation layer
- Current Gradio UI (as reference)

**New implementations needed:**

- PDF parsing experiments
- APE framework
- LLM rotation system
- React frontend
- Offline packaging

---

## Budget Allocation

**Together.ai ($20):**

- ~200K tokens × 50 experiments = 10M tokens
- Cost: ~$0.20-0.60 per 1M tokens (free tier first, then paid)
- Should cover extensive LLM testing

**GPU Compute ($20 + university resources):**

- Fine-tuning experiments (if pursued): Use Google Colab Pro or university cluster
- Embedding model training: Likely not needed, use pretrained
- Distillation: Use university resources if available

**Storage (VPS):**

- Store experiment artifacts, model weights, results
- Host production deployment if needed

---

## Risk Mitigation

- **Budget overrun:** Start with free tier models, prioritize experiments
- **Time constraints:** Focus on high-impact experiments first (embeddings, retrieval, LLMs)
- **Technical blockers:** Have fallback approaches for each technique
- **Sinhala data scarcity:** Use translation approach as reliable fallback

### To-dos

- [ ] Set up MLflow/WandB experiment tracking and create evaluation dataset from textbooks (50-100 Q&A pairs)
- [ ] Run baseline evaluation on current HuggingFace deployment and document all metrics
- [ ] Test 6-8 embedding models (BGE, E5, multilingual) and collect retrieval quality metrics
- [ ] Implement and compare semantic, BM25, hybrid retrieval with/without reranking
- [ ] Test chunking strategies (token-based variants, semantic, hierarchical, content-aware) and measure impact
- [ ] Compare PDF parsing methods (PyPDF, PDF-to-Tree, PyMuPDF) for text/equation/diagram extraction
- [ ] Test 8-10 LLM models on Together.ai (Llama, Mistral, Qwen variants) with standardized prompts
- [ ] Implement Automatic Prompt Engineering framework and compare generated vs manual prompts
- [ ] Test translation approaches, multilingual embeddings, and direct Sinhala models for comparative analysis
- [ ] Research and document AdaptLLM approach for Sinhala (implement if GPU budget allows)
- [ ] Consolidate all experiment results, run significance tests, create comparison tables and visualizations
- [ ] Build FastAPI backend with best configuration, source attribution, and image serving capabilities
- [ ] Develop React TypeScript frontend with chat interface, source citations, image viewer, and language toggle
- [ ] Document Minitron pruning approach and create quantized model for offline deployment
- [ ] Create offline installer package with embedded model and Docker compose configuration
- [ ] Create comprehensive documentation: API docs, user guide, deployment guide, and research findings report
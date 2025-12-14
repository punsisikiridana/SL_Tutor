# SL Tutor - Advanced RAG for Low-Resource Language Education

MSc Research Project: AI-Powered Educational Chatbot for English and Sinhala

## 🎓 Project Overview

An advanced Retrieval-Augmented Generation (RAG) system designed for Grade 11 Science education in Sri Lanka, supporting both English and Sinhala languages.

### Key Features

- 🌍 **Bilingual Support:** Works in English and Sinhala
- 📚 **Source Attribution:** Shows textbook page references
- 🎯 **Curriculum-Aligned:** Based on official Grade 11 Science textbooks
- 🔬 **Advanced RAG:** Multi-agent architecture with hybrid retrieval
- 📊 **Research Framework:** Systematic experimentation and evaluation
- 💰 **Cost-Effective:** Optimized for practical deployment

## 🏗️ Project Structure

```
SL_Tutor/
├── Enhanced_SL_Tutor/              # Main research system
│   ├── experiments/                # Experiment tracking and execution
│   ├── models/                     # LLM and embedding management
│   ├── retrieval/                  # Advanced retrieval (BM25, hybrid, reranking)
│   ├── agents/                     # Multi-agent RAG architecture
│   ├── evaluation/                 # Metrics and evaluation
│   └── data/                       # Test datasets and textbooks
│
├── Hugging_Face_Deployment/        # English deployment
│   └── sl_tutor/
│       ├── app.py                  # Gradio interface
│       ├── utils/                  # RAG utilities
│       └── vectorestore/           # Vector database
│
├── Hugging_Face_Deployment_Sinhala/ # Sinhala deployment
│   └── sl_tutor_sinhala/
│       └── (similar structure)
│
└── LLM_RAG_Model_Deployment/       # Original development
```

## 🚀 Quick Start

### Enhanced System (Research)

```bash
cd Enhanced_SL_Tutor

# Setup
python setup_experiments.py

# Add API key to .env
echo "TOGETHER_API_KEY=your_key" >> .env

# Run experiments
python -m experiments.week3_experiments --mode both --sample-size 5

# View results
mlflow ui
```

### Deployed System (Demo)

```bash
cd Hugging_Face_Deployment/sl_tutor
python app.py
```

## 📊 Research Contributions

### 1. Multi-Agent RAG Architecture
- Query processor agent
- Document retriever agent
- Answer synthesizer agent
- Quality validator agent

### 2. Hybrid Retrieval System
- Semantic search (dense embeddings)
- Lexical search (BM25)
- Cross-encoder reranking
- Multiple fusion methods (RRF, weighted)

### 3. Multilingual Support
- Translation-based approach (Google Translate)
- Multilingual embeddings
- Cross-lingual retrieval

### 4. Systematic Evaluation
- 26 test questions (English + Sinhala)
- Multiple metrics (Precision, Recall, MRR, BLEU, ROUGE)
- Cost tracking
- Statistical analysis

## 🎯 Experiment Results

### Embedding Models Tested (7 models)
- **Best:** bge-base-en (MRR=0.869)
- **Fastest:** bge-base-en (87ms)
- **Multilingual:** paraphrase-multilingual-mpnet (MRR=0.867)

### Retrieval Strategies Tested (6 strategies)
- **Best:** hybrid_weighted (MRR=0.889)
- **Improvement:** +4.7% over semantic baseline
- **Fastest:** bm25 (81ms)

### Models Supported
- **LLMs:** 12+ models (Llama, Mistral, Qwen, Aya)
- **Embeddings:** 12+ models (BGE, E5, multilingual)

## 💻 Technologies

- **LangChain** - RAG orchestration
- **ChromaDB** - Vector storage
- **MLflow** - Experiment tracking
- **Gradio** - User interface
- **FastAPI** - API backend
- **Together.ai** - LLM hosting
- **Sentence Transformers** - Embeddings

## 📚 Documentation

- [START_HERE.md](Enhanced_SL_Tutor/START_HERE.md) - Getting started
- [EXPERIMENT_GUIDE.md](Enhanced_SL_Tutor/EXPERIMENT_GUIDE.md) - Running experiments
- [WEEK3_RESULTS.md](Enhanced_SL_Tutor/WEEK3_RESULTS.md) - Experiment results
- [HuggingFace Deployments Report](HuggingFace_Deployments_Report.md) - Deployment details

## 🎓 Academic Context

**MSc Program:** Data Science and AI  
**Focus:** Low-resource language support for educational AI  
**Techniques Evaluated:**
- Embedding models comparison
- Retrieval strategies
- Translation approaches
- LLM model selection
- Cost-performance optimization

## 📈 Results Summary

- **26 test questions** created (15 EN + 11 SI)
- **13 experiments** run (embedding + retrieval)
- **24+ models** integrated and tested
- **4,745 lines** of production code
- **Cost:** $0.03 for initial experiments (under budget!)

## 🔬 Future Work

- Automatic Prompt Engineering (APE)
- Fine-tuning for Sinhala (AdaptLLM)
- Advanced chunking strategies
- PDF-to-Tree parsing
- Model pruning and distillation
- Offline deployment version

## 📄 License

MIT License - Free for educational use

## 👤 Author

**Punsisi Bandara Kiridana**  
MSc Data Science and AI  
Research Project: Advanced RAG for Low-Resource Languages

## 🙏 Acknowledgments

- Grade 11 Science textbooks (English & Sinhala)
- Together.ai for LLM access
- Open-source ML/NLP community

---

**Status:** Active Research Project  
**Last Updated:** November 2024  
**Completion Target:** December 2024


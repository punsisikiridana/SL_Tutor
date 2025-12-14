# SL Tutor Research - Experiment System

This document describes the experiment infrastructure for systematic evaluation of RAG configurations.

## Overview

The experiment system enables rigorous comparison of:
- **8+ Embedding Models** (BGE, E5, multilingual)
- **4 Retrieval Strategies** (semantic, BM25, hybrid, reranked)
- **12+ LLM Models** (Llama, Mistral, Qwen variants)
- **Multiple Chunking Approaches** (token-based, semantic, hierarchical)
- **Translation Methods** (Google Translate, alternatives, native)
- **Prompt Engineering** (manual vs APE-generated)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Experiment Manager                        │
│  - Orchestrates experiment execution                        │
│  - Tracks parameters and metrics                            │
│  - Manages cost and budget                                  │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
   ┌────▼────┐  ┌───▼────┐  ┌───▼─────┐
   │  LLM    │  │Embedding│  │Retrieval│
   │ Manager │  │ Manager │  │ System  │
   └────┬────┘  └───┬────┘  └───┬─────┘
        │           │            │
        └───────────┴────────────┘
                    │
            ┌───────▼────────┐
            │  Evaluation    │
            │  Metrics       │
            │  - Precision   │
            │  - Recall      │
            │  - MRR, NDCG   │
            │  - BLEU, ROUGE │
            │  - BERTScore   │
            └────────────────┘
```

## Components

### 1. ExperimentTracker (MLflow)

**Location:** `experiments/experiment_tracker.py`

**Key Classes:**
- `ExperimentTracker` - Core MLflow integration
- `ExperimentManager` - High-level orchestration
- `WandbTracker` - Optional W&B support

**Features:**
- Automatic parameter tracking
- Metric logging and aggregation
- Artifact management
- Cost tracking
- Result export (CSV, JSON, LaTeX)
- Comparison reports

**Example:**
```python
tracker = ExperimentTracker(experiment_name="embedding_comparison")
run_id = tracker.start_run(config)
tracker.log_metrics({"precision_at_3": 0.85, "mrr": 0.78})
tracker.log_cost(0.05)
tracker.end_run()
```

### 2. LLM Manager

**Location:** `models/llm_manager.py`

**Supported Providers:**
- Together.ai (primary)
- OpenAI
- Local models (via ctransformers)

**Features:**
- 12+ model presets
- Automatic token tracking
- Cost estimation per model
- Model rotation for A/B testing
- Unified generation interface

**Model Catalog:**
```python
LLMManager.TOGETHER_MODELS = {
    "llama-3.3-70b-free": "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
    "llama-3.1-8b": "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
    "mistral-7b": "mistralai/Mistral-7B-Instruct-v0.3",
    # ... 9 more models
}
```

**Pricing Built-in:**
```python
MODEL_PRICING = {
    "llama-3.3-70b-free": 0.0,
    "llama-3.1-8b": 0.18,
    "llama-3.1-70b": 0.88,
    # ... per 1M tokens
}
```

### 3. Embedding Manager

**Location:** `models/embedding_manager.py`

**Supported Models:**
- BGE (large, base, small)
- E5 (large, base, small)
- Multilingual (E5, MPNet, LaBSE)
- Lightweight (MiniLM variants)

**Features:**
- Normalized embeddings
- Cosine similarity computation
- Batch processing
- Multi-provider support

### 4. Baseline Runner

**Location:** `experiments/baseline_runner.py`

Evaluates your current deployed system to establish performance benchmarks.

**Evaluation Flow:**
1. Load test questions
2. Initialize current RAG system
3. For each question:
   - Retrieve relevant documents
   - Generate answer
   - Track latency and metadata
4. Calculate aggregate metrics
5. Estimate costs
6. Generate report

**Output:**
- Detailed JSON results per question
- Aggregate metrics
- Markdown report
- MLflow tracking

### 5. Experiment Runner

**Location:** `experiments/experiment_runner.py`

Automated execution of experiment suites.

**Experiment Types:**
- `run_embedding_experiments()` - Test embedding models
- `run_retrieval_experiments()` - Test retrieval strategies
- `run_llm_experiments()` - Test LLM models
- `run_chunking_experiments()` - Test chunking configs

**Features:**
- Sample size control (for quick testing)
- Automatic result aggregation
- CSV + JSON export
- Progress tracking

## Usage Patterns

### Pattern 1: Quick Test

```bash
# Test infrastructure with small sample
python -m experiments.experiment_runner --mode baseline --sample-size 5
```

### Pattern 2: Full Baseline

```bash
# Comprehensive baseline evaluation
python -m experiments.baseline_runner
```

### Pattern 3: Systematic Comparison

```python
from experiments.experiment_runner import ExperimentRunner

runner = ExperimentRunner()

# Test all embedding models
results = await runner.run_embedding_experiments(
    embedding_models=["bge-large-en", "bge-base-en", "e5-large"],
    sample_size=None  # Use all questions
)

# Results automatically saved and tracked
```

### Pattern 4: Custom Experiment

```python
from experiments.experiment_tracker import ExperimentManager, ExperimentConfig

manager = ExperimentManager()

config = ExperimentConfig(
    experiment_name="custom_test",
    run_name="my_configuration",
    embedding_model="BAAI/bge-large-en-v1.5",
    retrieval_strategy="hybrid",
    chunk_size=512,
    llm_model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
    llm_temperature=0.1
)

result = manager.run_experiment(config, evaluation_fn, test_queries)
```

## Metrics Collected

### Retrieval Metrics
- **Precision@K** - Accuracy of top-K results
- **Recall@K** - Coverage of relevant docs in top-K
- **MRR** - Mean Reciprocal Rank
- **NDCG@K** - Normalized Discounted Cumulative Gain
- **Hit Rate** - Percentage of queries with relevant docs

### Generation Metrics  
- **BLEU** - N-gram overlap with reference
- **ROUGE-L** - Longest common subsequence
- **BERTScore** - Semantic similarity via BERT
- **Semantic Similarity** - Cosine similarity of embeddings
- **Answer Length** - Character/word count

### Performance Metrics
- **Retrieval Latency** - Time to retrieve docs (ms)
- **Generation Latency** - Time to generate answer (ms)
- **Total Latency** - End-to-end time (ms)
- **Success Rate** - % of successful queries
- **Cost** - Estimated API cost (USD)

### Educational Metrics (Future)
- Curriculum alignment
- Grade-level appropriateness
- Factual accuracy
- Citation quality

## Data Flow

```
Test Question
    ↓
Retrieval (with config)
    ↓
Retrieved Documents
    ↓
LLM Generation (with config)
    ↓
Generated Answer
    ↓
Metric Calculation
    ↓
MLflow Logging
    ↓
Result Storage (JSON/CSV)
```

## Budget Management

### Cost Tracking

Every experiment automatically tracks:
- Token usage (estimated)
- API cost per query
- Total experiment cost
- Cost per metric point

### Budget Monitoring

```python
# Check total spend
tracker = ExperimentTracker()
results = tracker.get_experiment_results()
total_cost = results['metrics.total_cost_usd'].sum()
print(f"Spent: ${total_cost:.2f} / $20.00")

# Cost efficiency
results['cost_efficiency'] = results['metrics.mrr'] / results['metrics.total_cost_usd']
print(results.nlargest(5, 'cost_efficiency')[['params.llm_model', 'cost_efficiency']])
```

## Reproducibility

Every experiment logs:
- All hyperparameters
- Random seeds
- Model versions
- Dependency versions
- Timestamp
- System info

Experiments can be exactly reproduced using the logged configuration.

## Integration with Existing System

The experiment framework integrates with your current deployments:

**Uses existing:**
- Vector stores (from HuggingFace deployments)
- RAG implementation (`utils/build_rag.py`)
- Translation layer
- Test textbooks

**Extends with:**
- Multiple model support
- Advanced metrics
- Systematic tracking
- Statistical analysis

## Troubleshooting

### "ModuleNotFoundError: No module named 'mlflow'"

```bash
pip install mlflow
```

### "Experiment already exists"

This is normal - MLflow reuses existing experiments. Your runs will be added to the existing experiment.

### "TOGETHER_API_KEY not found"

```bash
# Check .env file
cat .env | grep TOGETHER_API_KEY

# Or set directly
export TOGETHER_API_KEY=your_key_here
```

### Results not showing in MLflow UI

```bash
# Check MLflow directory
ls -la mlruns/

# Restart MLflow UI with explicit path
mlflow ui --backend-store-uri file:./mlruns
```

## Advanced Features

### Custom Metrics

Add your own metrics to experiments:

```python
def custom_evaluation(config, queries):
    # Your evaluation logic
    metrics = {
        "my_custom_metric": 0.85,
        # ... standard metrics
    }
    return metrics, results, cost

manager.run_experiment(config, custom_evaluation, queries)
```

### Parallel Experiments

Run multiple experiments in parallel:

```python
import asyncio

async def run_parallel():
    tasks = [
        runner.run_embedding_experiments(["bge-large-en"]),
        runner.run_embedding_experiments(["e5-large"]),
    ]
    results = await asyncio.gather(*tasks)

asyncio.run(run_parallel())
```

### WandB Integration

Enable Weights & Biases for enhanced visualization:

```python
manager = ExperimentManager(use_wandb=True)
# Results will be logged to both MLflow and WandB
```

## For Your Thesis

### Generate Comparison Tables

```python
tracker = ExperimentTracker()

# Create LaTeX table
latex = tracker.generate_latex_table(
    metric_names=['precision_at_3', 'recall_at_3', 'mrr', 'bleu_score']
)

# Save to file
with open('tables/embedding_comparison.tex', 'w') as f:
    f.write(latex)
```

### Export All Results

```python
# CSV for Excel analysis
tracker.export_results('thesis_data/all_experiments.csv')

# Excel with multiple sheets
tracker.export_results('thesis_data/all_experiments.xlsx')

# JSON for programmatic analysis
tracker.export_results('thesis_data/all_experiments.json')
```

### Statistical Analysis

```python
from scipy import stats

# Load results
results = tracker.get_experiment_results()

# Compare two configurations
config_a = results[results['params.embedding_model'] == 'bge-large-en']
config_b = results[results['params.embedding_model'] == 'e5-large']

# Statistical test
t_stat, p_value = stats.ttest_ind(
    config_a['metrics.mrr'],
    config_b['metrics.mrr']
)

print(f"Significant difference: {p_value < 0.05}")
```

---

**Status: Week 1-2 Infrastructure Complete ✅**  
**Next: Run baseline evaluation and proceed to Week 3 experiments**


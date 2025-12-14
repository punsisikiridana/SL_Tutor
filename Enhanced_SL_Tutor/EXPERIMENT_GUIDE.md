# Experiment Guide - SL Tutor Research

This guide walks through running all experiments for your MSc research.

## Setup (5 minutes)

```bash
cd Enhanced_SL_Tutor

# Run automated setup
python setup_experiments.py

# Edit .env file with your API keys
nano .env  # Add TOGETHER_API_KEY

# Verify setup
python -c "import mlflow; print('✅ MLflow ready')"
```

## Week 1-2: Baseline Experiments

### Step 1: Run Baseline Evaluation

```bash
# This evaluates your current HuggingFace deployment
python -m experiments.experiment_runner --mode baseline

# Results will be in:
# - experiments/results/baseline/baseline_english_TIMESTAMP.json
# - experiments/results/baseline/baseline_sinhala_TIMESTAMP.json
# - experiments/results/baseline/baseline_english_report.md
```

**Expected output:**
- Performance metrics (latency, success rate)
- Retrieval quality metrics (precision, recall, MRR)
- Cost estimates

### Step 2: Review Baseline Results

```bash
# View baseline report
cat experiments/results/baseline/baseline_english_report.md

# Or open MLflow UI to browse results
mlflow ui --backend-store-uri file:./mlruns
# Then open http://localhost:5000
```

## Week 3: Embedding & Retrieval Experiments

### Test Embedding Models

```bash
# Test all embedding models (uses sample of 10 questions)
python -m experiments.experiment_runner --mode embedding --sample-size 10

# Full evaluation (all test questions)
python -m experiments.experiment_runner --mode embedding
```

**Models tested:**
- BGE variants (large, base, small)
- E5 variants (large, base)
- Multilingual models (for Sinhala support)

**Metrics collected:**
- Precision@1, @3, @5
- Recall@1, @3, @5
- MRR (Mean Reciprocal Rank)
- NDCG@5
- Retrieval latency

### Test Retrieval Strategies

```bash
# Test retrieval strategies
python -m experiments.experiment_runner --mode retrieval --sample-size 10
```

**Strategies tested:**
- Pure semantic (baseline)
- Pure BM25 (lexical)
- Hybrid (RRF fusion)
- Hybrid with reranking

## Week 4: Chunking & PDF Parsing Experiments

```bash
# Run chunking experiments
python -m experiments.chunking_experiments

# Run PDF parsing comparison
python -m experiments.pdf_parsing_experiments
```

## Week 5: LLM Model Experiments

```bash
# Test different LLM models
python -m experiments.experiment_runner --mode llm --sample-size 5

# Note: Uses free models first, then paid (budget: $20)
```

**Models tested:**
- Llama 3.3 70B (free, baseline)
- Llama 3.1 8B (cheap, fast)
- Llama 3.1 70B (paid, high quality)
- Mistral 7B
- Qwen 2.5 variants
- Multilingual models

## Week 6: Sinhala-Specific Experiments

```bash
# Test translation methods
python -m experiments.sinhala_experiments --mode translation

# Test native Sinhala models
python -m experiments.sinhala_experiments --mode native

# Compare all approaches
python -m experiments.sinhala_experiments --mode compare
```

## Viewing Results

### MLflow UI (Recommended)

```bash
mlflow ui --backend-store-uri file:./mlruns

# Open http://localhost:5000
# Browse experiments, compare runs, view metrics
```

### Export Results

```python
from experiments.experiment_tracker import ExperimentTracker

tracker = ExperimentTracker()

# Export to CSV
tracker.export_results("all_experiments.csv", format='csv')

# Export to Excel
tracker.export_results("all_experiments.xlsx", format='excel')

# Generate LaTeX table for thesis
latex = tracker.generate_latex_table(
    metric_names=['precision_at_3', 'mrr', 'bleu_score', 'avg_latency_ms']
)
print(latex)
```

### Create Comparison Report

```python
from experiments.experiment_tracker import ExperimentTracker

tracker = ExperimentTracker()
report = tracker.create_comparison_report()

# Save report
with open("experiment_comparison.md", 'w') as f:
    f.write(report)
```

## Analyzing Results

### Best Model Selection

```python
from experiments.experiment_tracker import ExperimentTracker

tracker = ExperimentTracker()

# Get best run by MRR
best_run = tracker.get_best_run(metric='mrr', mode='max')
print(f"Best model: {best_run.data.params['llm_model']}")
print(f"MRR: {best_run.data.metrics['mrr']}")

# Get best by cost efficiency
results = tracker.get_experiment_results()
results['cost_per_mrr'] = results['metrics.total_cost_usd'] / results['metrics.mrr']
best_efficiency = results.nsmallest(1, 'cost_per_mrr')
print(best_efficiency)
```

### Statistical Significance

```python
from scipy import stats
import pandas as pd

# Load results
tracker = ExperimentTracker()
results = tracker.get_experiment_results()

# Compare two configurations
config_a = results[results['params.embedding_model'] == 'bge-large-en']
config_b = results[results['params.embedding_model'] == 'e5-large']

# T-test on MRR
t_stat, p_value = stats.ttest_ind(
    config_a['metrics.mrr'], 
    config_b['metrics.mrr']
)

print(f"T-statistic: {t_stat:.4f}")
print(f"P-value: {p_value:.4f}")
print(f"Significant at α=0.05: {p_value < 0.05}")
```

## Budget Tracking

Monitor costs throughout experiments:

```python
from experiments.experiment_tracker import ExperimentTracker

tracker = ExperimentTracker()
results = tracker.get_experiment_results()

total_cost = results['metrics.total_cost_usd'].sum()
print(f"Total cost so far: ${total_cost:.2f}")
print(f"Budget remaining: ${20 - total_cost:.2f}")

# Cost by model
cost_by_model = results.groupby('params.llm_model')['metrics.total_cost_usd'].sum()
print("\nCost by model:")
print(cost_by_model.sort_values(ascending=False))
```

## Troubleshooting

### Import Errors

```bash
# Reinstall requirements
pip install -r requirements.txt --upgrade

# Check specific package
python -c "import mlflow; print(mlflow.__version__)"
```

### API Key Issues

```bash
# Verify API key is loaded
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Key loaded:', bool(os.getenv('TOGETHER_API_KEY')))"
```

### Vector Store Issues

```bash
# Rebuild vector store if corrupted
python -c "from utils.build_rag import RAG; rag = RAG(); rag.populate_vector_db()"
```

## Next Steps After Experiments

Once all experiments are complete (Week 6):

1. **Analyze Results:**
   - Generate comparison tables
   - Create visualizations
   - Run statistical tests
   - Select best configuration

2. **Document Findings:**
   - Write results section for thesis
   - Create figures and tables
   - Document best practices discovered

3. **Build Production App:**
   - Use best configuration from experiments
   - Implement React frontend
   - Create deployment package

See the main plan for detailed timeline and deliverables.


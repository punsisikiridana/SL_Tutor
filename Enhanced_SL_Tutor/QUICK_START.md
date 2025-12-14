# Quick Start Guide - Week 1-2 Implementation

This guide gets you started with the experiment infrastructure for your MSc research.

## 🚀 5-Minute Setup

```bash
# 1. Navigate to project
cd Enhanced_SL_Tutor

# 2. Run setup script
python setup_experiments.py

# 3. Add your Together.ai API key to .env
echo "TOGETHER_API_KEY=your_key_here" >> .env

# 4. Verify installation
python -c "import mlflow, langchain, chromadb; print('✅ All dependencies ready')"
```

## 📊 Run Your First Experiment

### Option 1: Run Baseline (Current System Evaluation)

```bash
# Evaluate your current HuggingFace deployment
python -m experiments.baseline_runner

# This will:
# ✅ Load test questions
# ✅ Run queries through existing system
# ✅ Calculate performance metrics
# ✅ Generate comparison baseline
```

**Output:**
- `experiments/results/baseline/baseline_english_YYYYMMDD_HHMMSS.json`
- `experiments/results/baseline/baseline_english_report.md`

### Option 2: Run Mock Experiment (Test Infrastructure)

```bash
# Test the experiment framework with mock data
python -m experiments.experiment_runner --mode baseline --sample-size 5

# This validates:
# ✅ MLflow tracking works
# ✅ Metrics calculation works
# ✅ Result storage works
```

## 📈 View Results

### MLflow UI (Recommended)

```bash
# Start MLflow tracking UI
mlflow ui --backend-store-uri file:./mlruns

# Open browser to http://localhost:5000
# You'll see:
# - All experiment runs
# - Metrics comparison charts
# - Parameter tracking
# - Cost tracking
```

### View JSON Results Directly

```bash
# Latest baseline results
cat experiments/results/baseline/baseline_english_*.json | jq '.metrics'

# View baseline report
cat experiments/results/baseline/baseline_english_report.md
```

## 🧪 What's Included

### Experiment Tracking Infrastructure
- ✅ **MLflow integration** - Track all experiments, parameters, metrics
- ✅ **Cost tracking** - Monitor API usage and costs
- ✅ **Metric collection** - Automated calculation of 10+ metrics
- ✅ **Result storage** - JSON + CSV exports for analysis

### Evaluation Datasets
- ✅ **English Q&A** - 15 questions covering biology, chemistry, physics
- ✅ **Sinhala Q&A** - 11 parallel questions in Sinhala
- ✅ **Multiple question types** - Definition, explanation, process, comparison
- ✅ **Difficulty levels** - Easy, medium, hard

### Model Management
- ✅ **LLM Manager** - Support for 12+ Together.ai models
- ✅ **Embedding Manager** - Support for 12+ embedding models
- ✅ **Model rotation** - Easy A/B testing across models
- ✅ **Cost estimation** - Per-model pricing built-in

### Experiment Runners
- ✅ **Baseline runner** - Evaluate current system
- ✅ **Embedding experiments** - Compare 7+ embedding models
- ✅ **Retrieval experiments** - Compare semantic, BM25, hybrid
- ✅ **LLM experiments** - Compare different language models
- ✅ **Automated execution** - Run suites of experiments

## 📋 Experiment Checklist

### Week 1-2: Foundation ✅
- [x] Install MLflow and dependencies
- [x] Create evaluation datasets
- [x] Build baseline runner
- [x] Set up Together.ai integration
- [ ] **Run baseline evaluation** ← Do this next!

### Week 3: Embeddings & Retrieval
- [ ] Run embedding model comparison (7 models)
- [ ] Implement BM25 retrieval
- [ ] Run retrieval strategy comparison (4 strategies)
- [ ] Analyze results and select best embedding

### Week 4: Chunking & PDF Parsing
- [ ] Test different chunk sizes (256, 512, 1024)
- [ ] Test chunk overlap variations (0%, 10%, 20%)
- [ ] Implement semantic chunking
- [ ] Compare PDF parsers (PyPDF, PyMuPDF, pdfplumber)

### Week 5: LLM Models & Prompts
- [ ] Test free tier models (4 models)
- [ ] Test paid tier models (4 models, budget $20)
- [ ] Implement Automatic Prompt Engineering
- [ ] Test prompt variations

### Week 6: Sinhala Techniques
- [ ] Test translation methods (Google, alternatives)
- [ ] Test multilingual embeddings
- [ ] Test native Sinhala models
- [ ] Research AdaptLLM framework

## 💡 Tips

### Save Money
- Start with `--sample-size 5` for quick testing
- Use free tier models first
- Monitor costs with: `tracker.get_experiment_results()['metrics.total_cost_usd'].sum()`

### Speed Up Experiments
- Use smaller embedding models for initial tests
- Test with sample_size before full evaluation
- Run experiments in parallel (advanced)

### Track Progress
- MLflow UI shows all experiments in one place
- Export to CSV for spreadsheet analysis
- Generate LaTeX tables for thesis

## 🔧 Common Commands

```bash
# List available models
python -c "from models.llm_manager import LLMManager; print(LLMManager.list_available_models())"

# List available embeddings
python -c "from models.embedding_manager import EmbeddingManager; print(EmbeddingManager.list_available_models())"

# Check API key
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Key set:', bool(os.getenv('TOGETHER_API_KEY')))"

# View experiment results
python -c "from experiments.experiment_tracker import ExperimentTracker; t=ExperimentTracker(); print(t.get_experiment_results().shape)"
```

## 📊 Expected Results

After Week 1-2, you should have:
- ✅ Baseline metrics for English system
- ✅ Baseline metrics for Sinhala system  
- ✅ Working experiment infrastructure
- ✅ Test datasets ready

After Week 3-6, you should have:
- ✅ Comparison data for 30+ configurations
- ✅ Statistical analysis of different approaches
- ✅ Best configuration identified
- ✅ Thesis-ready tables and charts

## 🆘 Need Help?

Check these files:
- `EXPERIMENT_GUIDE.md` - Detailed guide for all experiments
- `experiments/experiment_tracker.py` - Tracking implementation
- `experiments/baseline_runner.py` - Baseline evaluation
- `models/llm_manager.py` - LLM model management

## Next Steps

1. **Run baseline now:**
   ```bash
   python -m experiments.baseline_runner
   ```

2. **Review results in MLflow UI:**
   ```bash
   mlflow ui
   ```

3. **Proceed to Week 3 experiments:**
   ```bash
   python -m experiments.experiment_runner --mode embedding --sample-size 10
   ```

Ready to start your research experiments! 🎓


# Baseline Evaluation Fixes

## Issues Resolved

### Issue 1: Embedding Dimension Mismatch ✅
**Error**: `Collection expecting embedding with dimension of 768, got 1024`

**Root Cause**: Wrong embedding model in baseline wrapper
- Original vector stores: `BAAI/bge-base-en-v1.5` (768 dims)
- Baseline wrapper was using: `BAAI/bge-large-en-v1.5` (1024 dims)

**Fix Applied**: Updated `integration/baseline_wrapper.py` line 108
```python
os.environ['EMBED_MODEL'] = 'BAAI/bge-base-en-v1.5'  # Changed from large to base
```

**Status**: ✅ FIXED - Embedding model now loads correctly


### Issue 2: Missing deep-translator Package ✅
**Error**: `No module named 'deep_translator'`

**Root Cause**: The legacy HuggingFace deployment uses `deep-translator` for Sinhala translation, but it wasn't installed in the new virtual environment.

**Fix Applied**: Installed missing dependency
```bash
pip install deep-translator
```

**Dependencies Added**:
- `deep-translator==1.11.4`
- `beautifulsoup4==4.14.2`
- `soupsieve==2.8`

**Status**: ✅ FIXED - Package installed and ready


## Test Run Status

### Successful Steps
1. ✅ Virtual environment activated
2. ✅ Embedding model loaded correctly (`bge-base-en-v1.5`)
3. ✅ Vector stores connected (ChromaDB)
4. ✅ LLM initialized (Together AI)
5. ✅ Document retrieval working
6. ✅ Both English (15 questions) and Sinhala (10 questions) systems initialized

### What Should Work Now
- All 25 questions should evaluate successfully
- Retrieval should return documents
- LLM should generate answers
- Metrics should be calculated
- Results should save to MLflow

## Next: Run Baseline Again

```bash
source venv/bin/activate
python -m experiments.baseline_runner
```

**Expected Runtime**: ~5-7 minutes (with API calls to Together AI)

**Expected Output**:
- ✅ Successful retrieval for each question
- ✅ Generated answers
- ✅ Metrics calculations
- ✅ Cost estimates
- ✅ Results saved to `experiments/results/baseline/`

## Package Versions

| Package | Version | Purpose |
|---------|---------|---------|
| `sentence-transformers` | 5.1.1 | Embedding models |
| `langchain` | 0.1.0 | RAG framework |
| `chromadb` | 1.2.0 | Vector database |
| `deep-translator` | 1.11.4 | Translation (Sinhala) |
| `torch` | 2.8.0 | PyTorch backend |
| `together` | 0.2.7 | Together AI API |

## Notes

### LangChain Deprecation Warnings
You'll see warnings about deprecated LangChain classes:
- `HuggingFaceBgeEmbeddings` → Use `langchain-huggingface`
- `Chroma` → Use `langchain-chroma`
- `get_relevant_documents()` → Use `invoke()`

**Impact**: None - these are just warnings. The old code still works fine for baseline evaluation.

### Why Keep Old Code?
We're intentionally using the OLD baseline code to:
1. Compare apples-to-apples with your original deployment
2. Establish true baseline metrics
3. Show improvement from enhanced system

The enhanced system will use modern LangChain patterns.

## Troubleshooting

If you still get errors, check:
1. Virtual environment is activated: `which python` should show `venv/bin/python`
2. Deep-translator installed: `pip show deep-translator`
3. Embedding model correct: Should load `bge-base-en-v1.5` not `bge-large`
4. Vector stores exist: Check `Hugging_Face_Deployment/sl_tutor/vectorestore/`

## Summary

✅ **2/2 Issues Fixed**
- Embedding dimension mismatch → RESOLVED
- Missing deep-translator → RESOLVED

🎯 **Ready to run baseline evaluation!**

The system should now successfully:
- Query the original vector stores
- Retrieve relevant documents  
- Generate answers using the baseline LLM
- Calculate evaluation metrics
- Save results for comparison


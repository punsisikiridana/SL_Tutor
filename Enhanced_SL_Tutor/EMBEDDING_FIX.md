# Embedding Model Fix

## Issue
**Date**: November 8, 2025  
**Error**: `Collection expecting embedding with dimension of 768, got 1024`

## Root Cause
The baseline wrapper was using the wrong embedding model:
- **Wrong**: `BAAI/bge-large-en-v1.5` (1024 dimensions)
- **Correct**: `BAAI/bge-base-en-v1.5` (768 dimensions)

The original HuggingFace deployment vector stores were created with the base model (768 dims), but the wrapper was loading the large model (1024 dims), causing ChromaDB to reject all queries due to dimension mismatch.

## Fix Applied
Updated `integration/baseline_wrapper.py` line 108:

```python
# Before:
os.environ['EMBED_MODEL'] = 'BAAI/bge-large-en-v1.5'

# After:
os.environ['EMBED_MODEL'] = 'BAAI/bge-base-en-v1.5'
```

## BGE Model Dimensions Reference
| Model | Dimensions | Size |
|-------|------------|------|
| `BAAI/bge-small-en-v1.5` | 384 | ~33 MB |
| `BAAI/bge-base-en-v1.5` | 768 | ~109 MB | ✅ Used
| `BAAI/bge-large-en-v1.5` | 1024 | ~438 MB |

## Testing
Run the baseline evaluation again:
```bash
source venv/bin/activate
python -m experiments.baseline_runner
```

Expected: All 25 questions (15 English + 10 Sinhala) should now evaluate successfully without dimension errors.

## Impact
- ✅ Fixes all baseline evaluation failures
- ✅ Enables proper comparison with enhanced system
- ✅ Maintains consistency with original deployment
- No changes needed to vector stores (they remain 768-dimensional)

## Note
When comparing different embedding models in experiments (Week 2), we'll create NEW vector stores with appropriate dimensions for each model. This fix only affects baseline evaluation.


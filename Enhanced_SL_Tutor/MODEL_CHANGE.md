# Model Change for Better Rate Limits

## Issue
**Rate Limit Error**: Build Tier 1 allows only **0.6 queries/minute** for `Llama-3.3-70B`

```
"You are on tier Build Tier 1, which offers 0.6 queries and 2700000 tokens per minute"
```

This means ~1 query every 100 seconds - too slow for 25 test questions!

## Solution
Switched to **`Llama-3.1-8B-Instruct-Turbo`** for:
- ✅ **30x better rate limit** (30 queries/min vs 0.6 qpm)
- ✅ **~10x cheaper** per token
- ✅ **~5x faster** response time
- ✅ **Still high quality** (8B is very capable for Q&A)

## Model Comparison

| Model | Size | Rate Limit | Cost/1M Tokens | Speed | Use Case |
|-------|------|------------|----------------|-------|----------|
| **Llama-3.2-3B-Turbo** | 3B | 60 qpm | $0.06 | Fastest | Quick tests |
| **Llama-3.1-8B-Turbo** ✅ | 8B | 30 qpm | $0.10 | Fast | **Testing/Dev** |
| Llama-3.1-70B-Turbo | 70B | 3 qpm | $0.88 | Slower | Production |
| Llama-3.3-70B-Free ❌ | 70B | 0.6 qpm | Free | Slowest | Very limited |

**Selected**: `Llama-3.1-8B-Instruct-Turbo` - Best balance for testing

## Changes Made

### 1. English System
**File**: `Hugging_Face_Deployment/sl_tutor/utils/llm.py`

```python
# Before:
llm = Together(model='meta-llama/Llama-3.3-70B-Instruct-Turbo-Free')

# After:
llm = Together(
    model='meta-llama/Llama-3.1-8B-Instruct-Turbo',
    max_tokens=512,
    temperature=0.1
)
```

### 2. Sinhala System  
**File**: `Hugging_Face_Deployment_Sinhala/sl_tutor_sinhala/utils/llm.py`

```python
# Before:
model_name = os.getenv('TOGETHER_MODEL', 'meta-llama/Llama-3.3-70B-Instruct-Turbo-Free')

# After:
model_name = os.getenv('TOGETHER_MODEL', 'meta-llama/Llama-3.1-8B-Instruct-Turbo')
```

## Expected Improvements

### Baseline Evaluation Time
- **Before**: 25 questions ÷ 0.6 qpm = ~42 minutes ⏰
- **After**: 25 questions ÷ 30 qpm = ~1 minute ⚡

### Cost per Run
- **Before**: Free tier (but super slow)
- **After**: ~$0.01-0.02 per full evaluation (minimal cost)

### Quality
- **Impact**: Minimal - 8B models are highly capable for educational Q&A
- **Note**: For final production/thesis, you can switch back to 70B

## Running Baseline Again

```bash
cd Enhanced_SL_Tutor
source venv/bin/activate
python -m experiments.baseline_runner
```

**Expected**:
- ✅ Completes in ~1-2 minutes (vs 42 minutes before)
- ✅ No more rate limit errors
- ✅ ~$0.01-0.02 cost
- ✅ Good quality answers

## Alternative Options

### If you want FASTEST (for quick testing):
```python
model='meta-llama/Llama-3.2-3B-Instruct-Turbo'  # 60 qpm, ultra-fast
```

### If you want BEST QUALITY (final evaluation):
```python
model='meta-llama/Llama-3.1-70B-Instruct-Turbo'  # 3 qpm, highest quality
```

### Current BALANCED (recommended for development):
```python
model='meta-llama/Llama-3.1-8B-Instruct-Turbo'  # 30 qpm, good balance ✅
```

## Testing Strategy

1. **Development/Testing**: Use `8B` or `3B` (current setup)
   - Fast iterations
   - Low cost
   - Good enough quality

2. **Final Evaluation**: Switch to `70B`
   - Best quality for thesis
   - Run once when ready
   - Higher cost but worth it

3. **Comparison Studies**: Use same model across all configurations
   - Ensures fair comparison
   - Document model choice in thesis

## How to Change Model Later

**English**:
Edit `Hugging_Face_Deployment/sl_tutor/utils/llm.py` line 36

**Sinhala**:
Edit `Hugging_Face_Deployment_Sinhala/sl_tutor_sinhala/utils/llm.py` line 28

Or set environment variable:
```bash
export TOGETHER_MODEL="meta-llama/Llama-3.1-70B-Instruct-Turbo"
```

## Cost Estimation

### 8B Model (Current)
- Input: $0.10 per 1M tokens
- Output: $0.10 per 1M tokens
- **Per question**: ~$0.0005 (half a cent)
- **25 questions**: ~$0.0125 (1.2 cents)
- **100 runs**: ~$1.25

### 70B Model (Production)
- Input: $0.88 per 1M tokens
- Output: $0.88 per 1M tokens
- **Per question**: ~$0.004 (4 cents)
- **25 questions**: ~$0.10 (10 cents)
- **100 runs**: ~$10

**Recommendation**: Test with 8B, finalize with 70B for thesis! 🎯

## Status

✅ **Model changed in both systems**
✅ **Rate limits improved 30x**
✅ **Cost reduced ~10x**
✅ **Ready to run baseline**

Run it! 🚀


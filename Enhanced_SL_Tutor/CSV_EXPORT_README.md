# 📊 CSV Export Feature - Quick Start

## What's New?

The baseline runner now **automatically exports CSV files** with all question-answer pairs and metrics!

## What You Get

After running baseline evaluation:

```
experiments/results/baseline/
├── baseline_english_20251109_001234.csv  ← 📊 Open in Excel!
├── baseline_sinhala_20251109_001234.csv  ← 📊 Open in Excel!
├── baseline_english_20251109_001234.json ← Full data
└── baseline_sinhala_20251109_001234.json ← Full data
```

## CSV Contents

Each CSV file contains:

| Column | What It Shows |
|--------|---------------|
| `question_id` | Question identifier (bio_001, phys_002, etc.) |
| `question` | The actual question text |
| `question_type` | Type (factual, conceptual, application) |
| `generated_answer` | The AI's answer |
| `expected_answer` | Ground truth answer |
| `success` | TRUE if generation succeeded |
| `retrieval_time_ms` | How long to retrieve docs (milliseconds) |
| `generation_time_ms` | How long to generate answer |
| `total_time_ms` | Total processing time |
| `retrieved_docs_count` | Number of documents retrieved |
| `answer_length` | Answer length in characters |
| `error` | Error message (if failed) |

**Plus**: Summary metrics at the bottom of each file!

## Quick Usage

### 1. Run Baseline
```bash
python -m experiments.baseline_runner
```

### 2. Open in Excel
```bash
# Mac
open experiments/results/baseline/baseline_english_*.csv

# Windows
start experiments/results/baseline/baseline_english_*.csv

# Linux
xdg-open experiments/results/baseline/baseline_english_*.csv
```

### 3. Compare Multiple Runs
```bash
python experiments/compare_results.py experiments/results/baseline/*.csv
```

## What to Look For

✅ **Success Rate**: How many questions succeeded?  
✅ **Response Times**: Which questions are slow?  
✅ **Answer Lengths**: Are answers too short/long?  
✅ **Error Patterns**: Do certain question types fail?  
✅ **Retrieved Docs**: Is retrieval working well?  

## Example Analysis

**In Excel/Sheets**:
1. Sort by `success` to see failures
2. Sort by `total_time_ms` to find slow questions
3. Filter by `question_type` to analyze by category
4. Compare `answer_length` across types
5. Create pivot tables for insights

**In Python**:
```python
import pandas as pd

df = pd.read_csv('baseline_english_20251109_001234.csv')

# Show failures
failures = df[df['success'] == False]
print(failures[['question_id', 'question', 'error']])

# Average time by question type
print(df.groupby('question_type')['total_time_ms'].mean())

# Slowest questions
print(df.nlargest(5, 'total_time_ms')[['question_id', 'total_time_ms']])
```

## Benefits

✅ **Easy Comparison**: Side-by-side in spreadsheets  
✅ **Quick Analysis**: Sort, filter, pivot tables  
✅ **Share Results**: Email CSV to advisor  
✅ **Thesis Ready**: Import into charts  
✅ **Version Control**: Track changes over time  

## Next Steps

1. ✅ Run baseline to generate CSVs
2. ✅ Open in Excel/Google Sheets
3. ✅ Analyze question-level performance
4. ✅ Compare different configurations
5. ✅ Use insights to improve system

📖 See `CSV_EXPORT_GUIDE.md` for detailed documentation!


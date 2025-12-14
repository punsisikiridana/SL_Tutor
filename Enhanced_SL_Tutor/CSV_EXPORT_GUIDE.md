# CSV Export & Comparison Guide

## Overview

The baseline evaluation now automatically exports results to **CSV files** for easy viewing and comparison in Excel, Google Sheets, or pandas.

## What's Exported

### CSV Columns

| Column | Description |
|--------|-------------|
| `question_id` | Unique question identifier |
| `question` | The actual question text |
| `question_type` | Type (factual, conceptual, etc.) |
| `generated_answer` | AI-generated answer |
| `expected_answer` | Ground truth answer |
| `success` | TRUE/FALSE evaluation success |
| `retrieval_time_ms` | Document retrieval time (milliseconds) |
| `generation_time_ms` | Answer generation time (milliseconds) |
| `total_time_ms` | Total processing time |
| `retrieved_docs_count` | Number of retrieved documents |
| `answer_length` | Length of generated answer (characters) |
| `error` | Error message if failed |

### Summary Metrics

At the end of each CSV file, summary metrics are included:
- Average times
- Success rates
- Document counts
- Overall performance metrics

## File Locations

After running baseline:
```
Enhanced_SL_Tutor/experiments/results/baseline/
├── baseline_english_20251109_001234.csv  ← CSV for Excel
├── baseline_english_20251109_001234.json ← Full data
├── baseline_sinhala_20251109_001234.csv  ← CSV for Excel
├── baseline_sinhala_20251109_001234.json ← Full data
├── baseline_english_report.md            ← Human-readable
└── baseline_sinhala_report.md            ← Human-readable
```

## How to Use

### 1. Run Baseline Evaluation

```bash
source venv/bin/activate
python -m experiments.baseline_runner
```

**Output includes**:
- ✅ JSON files (complete data)
- ✅ CSV files (spreadsheet-ready)
- ✅ Markdown reports (human-readable)

### 2. Open in Excel/Google Sheets

**Excel**:
```bash
open experiments/results/baseline/baseline_english_*.csv
```

**Google Sheets**:
1. Go to Google Sheets
2. File → Import
3. Upload the CSV file
4. Data will be formatted in columns

### 3. Compare Multiple Runs

Use the comparison utility:

```bash
# Compare all English baseline runs
python experiments/compare_results.py experiments/results/baseline/baseline_english_*.csv

# Compare with output file
python experiments/compare_results.py \
    experiments/results/baseline/*.csv \
    --output comparison_summary.csv
```

**Output**:
```
📊 Comparing 3 result files...
======================================================================

✅ Loaded: baseline_english_20251109_001234.csv
   Questions: 15
   Success rate: 15/15 (100.0%)

✅ Loaded: baseline_english_20251109_002345.csv
   Questions: 15
   Success rate: 14/15 (93.3%)

======================================================================
COMPARISON SUMMARY
======================================================================

Run                    Total  Success  Failed  Success%  Avg Time(ms)
baseline_english_1        15       15       0    100.00         1234
baseline_english_2        15       14       1     93.33         1456
```

### 4. Analyze in Pandas

```python
import pandas as pd

# Load results
df = pd.read_csv('experiments/results/baseline/baseline_english_20251109_001234.csv')

# Filter successful answers only
successful = df[df['success'] == True]

# Analyze by question type
print(successful.groupby('question_type').agg({
    'total_time_ms': 'mean',
    'answer_length': 'mean',
    'retrieved_docs_count': 'mean'
}))

# Find slowest questions
slowest = df.nlargest(5, 'total_time_ms')[['question_id', 'question', 'total_time_ms']]
print(slowest)

# Compare answer quality (if you have reference answers)
df['answer_similarity'] = df.apply(lambda row: 
    calculate_similarity(row['generated_answer'], row['expected_answer']), 
    axis=1
)
```

## Comparison Workflows

### Compare Languages

```python
import pandas as pd

english = pd.read_csv('baseline_english_20251109_001234.csv')
sinhala = pd.read_csv('baseline_sinhala_20251109_001234.csv')

comparison = pd.DataFrame({
    'Language': ['English', 'Sinhala'],
    'Avg Time (ms)': [
        english['total_time_ms'].mean(),
        sinhala['total_time_ms'].mean()
    ],
    'Success Rate': [
        english['success'].mean(),
        sinhala['success'].mean()
    ],
    'Avg Answer Length': [
        english['answer_length'].mean(),
        sinhala['answer_length'].mean()
    ]
})

print(comparison)
```

### Track Progress Over Time

```python
import pandas as pd
import glob

# Load all baseline runs
files = sorted(glob.glob('experiments/results/baseline/baseline_english_*.csv'))

results = []
for file in files:
    df = pd.read_csv(file)
    results.append({
        'timestamp': file.split('_')[-1].replace('.csv', ''),
        'success_rate': df['success'].mean(),
        'avg_time': df['total_time_ms'].mean()
    })

timeline = pd.DataFrame(results)
print(timeline)

# Plot progress
import matplotlib.pyplot as plt
timeline.plot(x='timestamp', y='success_rate', kind='line')
plt.show()
```

## Excel Formulas

Useful formulas for analysis in Excel:

### Success Rate
```excel
=COUNTIF(F:F,TRUE)/COUNTA(F:F)*100
```

### Average Time (excluding errors)
```excel
=AVERAGEIF(F:F,TRUE,I:I)
```

### Answer Length Distribution
```excel
=FREQUENCY(K:K,{0,100,200,300,400,500})
```

### Filter Long Answers
```excel
=FILTER(A:K, K:K>500)
```

## Comparison Features

The `compare_results.py` script provides:

1. **Summary Statistics**
   - Success rates across runs
   - Average response times
   - Answer length distributions

2. **Question-by-Question**
   - Side-by-side comparison
   - Identify questions that improved/degraded
   - Spot patterns in failures

3. **Export Options**
   - Save comparison to new CSV
   - Ready for charts/graphs
   - Import into analysis tools

## Tips for Analysis

### 1. Identify Problem Questions
Filter rows where `success == FALSE` to see which questions consistently fail.

### 2. Analyze by Question Type
Group by `question_type` to see if certain types perform better.

### 3. Time Analysis
Sort by `total_time_ms` to find slow queries that might need optimization.

### 4. Answer Quality
Compare `answer_length` and `retrieved_docs_count` to understand answer patterns.

### 5. Track Improvements
Compare CSV files before and after changes to measure improvement.

## Integration with MLflow

CSV files complement MLflow tracking:
- **MLflow**: High-level metrics, parameters, model tracking
- **CSV**: Detailed question-level data, easy spreadsheet analysis
- **JSON**: Complete raw data for programmatic analysis

## Example Workflow

```bash
# 1. Run baseline
python -m experiments.baseline_runner

# 2. Open in Excel
open experiments/results/baseline/baseline_english_*.csv

# 3. Make changes to system
# ... modify embedding model, chunking, etc ...

# 4. Run again
python -m experiments.baseline_runner

# 5. Compare results
python experiments/compare_results.py \
    experiments/results/baseline/baseline_english_*.csv \
    --output comparison.csv

# 6. Open comparison
open comparison.csv
```

## Benefits

✅ **Easy Viewing**: Open directly in Excel/Sheets  
✅ **Quick Comparison**: Side-by-side in spreadsheet  
✅ **Flexible Analysis**: Use Excel formulas, pandas, R, etc.  
✅ **Share Results**: Email CSV to advisors/colleagues  
✅ **Version Control**: Track in git (small text files)  
✅ **Thesis Ready**: Import into thesis charts/tables  

## Next Steps

1. Run your baseline to generate CSVs
2. Open in Excel/Sheets to explore
3. Use comparison script for multiple runs
4. Analyze patterns in successful vs failed questions
5. Use insights to improve your system

Happy analyzing! 📊


# Test Datasets for Evaluation

This directory contains evaluation datasets for systematic testing of the SL Tutor system.

## Dataset Structure

Each dataset follows this JSON schema:

```json
{
  "dataset_name": "string",
  "language": "english|sinhala",
  "subject": "science",
  "grade_level": 11,
  "created_date": "ISO 8601 timestamp",
  "questions": [
    {
      "id": "string",
      "question": "string",
      "question_type": "definition|explanation|process|comparison|application",
      "expected_answer": "string",
      "relevant_pages": [1, 2, 3],
      "relevant_sections": ["Section name"],
      "difficulty": "easy|medium|hard",
      "topics": ["topic1", "topic2"],
      "metadata": {}
    }
  ]
}
```

## Available Datasets

- `science_g11_english_qa.json` - English questions from Grade 11 Science
- `science_g11_sinhala_qa.json` - Sinhala questions from Grade 11 Science
- `science_g11_mixed_qa.json` - Mixed language questions for cross-lingual testing

## Usage

```python
from Enhanced_SL_Tutor.data.test_datasets import load_test_dataset

dataset = load_test_dataset("science_g11_english_qa.json")
questions = dataset["questions"]
```


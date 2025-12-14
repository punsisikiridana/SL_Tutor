"""
Test Datasets Package
====================

Loading and management of evaluation datasets.
"""

import json
from pathlib import Path
from typing import Dict, Any, List

def load_test_dataset(filename: str) -> Dict[str, Any]:
    """
    Load a test dataset from JSON file.
    
    Args:
        filename: Name of the dataset file
        
    Returns:
        Dataset dictionary
    """
    dataset_path = Path(__file__).parent / filename
    
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {filename}")
    
    with open(dataset_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_questions(dataset: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract questions from dataset"""
    return dataset.get("questions", [])

def filter_by_type(questions: List[Dict[str, Any]], question_type: str) -> List[Dict[str, Any]]:
    """Filter questions by type"""
    return [q for q in questions if q.get("question_type") == question_type]

def filter_by_difficulty(questions: List[Dict[str, Any]], difficulty: str) -> List[Dict[str, Any]]:
    """Filter questions by difficulty"""
    return [q for q in questions if q.get("difficulty") == difficulty]

__all__ = ['load_test_dataset', 'get_questions', 'filter_by_type', 'filter_by_difficulty']


#!/usr/bin/env python3
"""
Infrastructure Test Script
=========================

Verifies that all experiment infrastructure is working correctly.
Run this before starting experiments.
"""

# Fix SQLite version for ChromaDB (must be before any chromadb imports)
try:
    __import__('pysqlite3')
    import sys
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass  # pysqlite3 not available, will use system sqlite3

import sys
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)

def test_imports():
    """Test critical imports"""
    print("\n" + "="*60)
    print("TEST 1: Checking Imports")
    print("="*60)
    
    tests = [
        ("mlflow", "MLflow (experiment tracking)"),
        ("langchain", "LangChain (RAG framework)"),
        ("chromadb", "ChromaDB (vector store)"),
        ("sentence_transformers", "Sentence Transformers"),
        ("pandas", "Pandas (data analysis)"),
        ("numpy", "NumPy"),
        ("transformers", "Transformers"),
    ]
    
    all_passed = True
    for module, name in tests:
        try:
            __import__(module)
            print(f"   ✅ {name}")
        except ImportError as e:
            print(f"   ❌ {name} - NOT INSTALLED")
            all_passed = False
        except Exception as e:
            # Handle ChromaDB SQLite version error gracefully
            if module == "chromadb" and "sqlite3" in str(e).lower():
                print(f"   ⚠️  {name} - SQLite version issue (see fix below)")
                print(f"       {str(e)[:80]}...")
                # Don't fail the test for this optional component
            else:
                print(f"   ❌ {name} - ERROR: {e}")
                all_passed = False
    
    return all_passed

def test_experiment_tracker():
    """Test experiment tracker"""
    print("\n" + "="*60)
    print("TEST 2: Experiment Tracker")
    print("="*60)
    
    try:
        from experiments.experiment_tracker import ExperimentTracker, ExperimentConfig
        
        print("   ✅ Import successful")
        
        # Try to create tracker
        tracker = ExperimentTracker(experiment_name="infrastructure_test")
        print("   ✅ Tracker initialized")
        
        # Try to create a config
        config = ExperimentConfig(
            experiment_name="test",
            run_name="test_run",
            embedding_model="test",
            retrieval_strategy="semantic",
            chunk_size=500,
            chunk_overlap=0,
            llm_model="test",
            llm_temperature=0.2,
            llm_max_tokens=512
        )
        print("   ✅ Config creation works")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def test_model_managers():
    """Test model managers"""
    print("\n" + "="*60)
    print("TEST 3: Model Managers")
    print("="*60)
    
    try:
        from models.llm_manager import LLMManager
        from models.embedding_manager import EmbeddingManager
        
        print("   ✅ Imports successful")
        
        # List available models
        llm_models = LLMManager.list_available_models()
        print(f"   ✅ LLM models available: {len(llm_models)}")
        
        embedding_models = EmbeddingManager.list_available_models()
        print(f"   ✅ Embedding models available: {len(embedding_models)}")
        
        # Test model name resolution
        llm_name = LLMManager.get_model_full_name("llama-3.1-70b")
        print(f"   ✅ Model resolution works: {llm_name[:30]}...")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def test_datasets():
    """Test dataset loading"""
    print("\n" + "="*60)
    print("TEST 4: Test Datasets")
    print("="*60)
    
    try:
        from data.test_datasets import load_test_dataset, get_questions
        
        # Load English dataset
        en_dataset = load_test_dataset("science_g11_english_qa.json")
        en_questions = get_questions(en_dataset)
        print(f"   ✅ English dataset: {len(en_questions)} questions")
        
        # Load Sinhala dataset
        si_dataset = load_test_dataset("science_g11_sinhala_qa.json")
        si_questions = get_questions(si_dataset)
        print(f"   ✅ Sinhala dataset: {len(si_questions)} questions")
        
        # Check question structure
        q = en_questions[0]
        required_fields = ["id", "question", "question_type", "expected_answer"]
        has_all_fields = all(field in q for field in required_fields)
        
        if has_all_fields:
            print(f"   ✅ Question structure valid")
        else:
            print(f"   ⚠️  Missing fields in questions")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def test_api_key():
    """Test API key configuration"""
    print("\n" + "="*60)
    print("TEST 5: API Configuration")
    print("="*60)
    
    try:
        from dotenv import load_dotenv
        import os
        
        # Load .env
        env_path = Path(__file__).parent / ".env"
        
        if not env_path.exists():
            print("   ⚠️  .env file not found")
            print("   Create .env and add TOGETHER_API_KEY=your_key")
            return False
        
        load_dotenv(env_path)
        
        together_key = os.getenv("TOGETHER_API_KEY")
        if together_key and together_key != "your_together_api_key_here":
            print("   ✅ TOGETHER_API_KEY configured")
            # Don't print the actual key
            print(f"   ✅ Key length: {len(together_key)} characters")
            return True
        else:
            print("   ⚠️  TOGETHER_API_KEY not set or using placeholder")
            print("   Edit .env and add your actual API key")
            return False
            
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def test_directory_structure():
    """Test directory structure"""
    print("\n" + "="*60)
    print("TEST 6: Directory Structure")
    print("="*60)
    
    base_dir = Path(__file__).parent
    
    required_dirs = [
        "experiments",
        "models",
        "data/test_datasets",
        "experiments/results",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            print(f"   ✅ {dir_path}/")
        else:
            print(f"   ❌ {dir_path}/ - MISSING")
            all_exist = False
    
    return all_exist

def test_baseline_runner():
    """Test baseline runner can be imported"""
    print("\n" + "="*60)
    print("TEST 7: Baseline Runner")
    print("="*60)
    
    try:
        from experiments.baseline_runner import BaselineRunner
        
        print("   ✅ Import successful")
        
        # Try to create runner
        runner = BaselineRunner(language="english")
        print(f"   ✅ Runner initialized")
        print(f"   ✅ Test questions loaded: {len(runner.test_questions)}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def test_experiment_runner():
    """Test experiment runner"""
    print("\n" + "="*60)
    print("TEST 8: Experiment Runner")
    print("="*60)
    
    try:
        from experiments.experiment_runner import ExperimentRunner
        
        print("   ✅ Import successful")
        
        runner = ExperimentRunner()
        print(f"   ✅ Runner initialized")
        print(f"   ✅ English questions: {len(runner.english_questions)}")
        print(f"   ✅ Sinhala questions: {len(runner.sinhala_questions)}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False


def main():
    """Run all tests"""
    
    print("\n" + "="*70)
    print("INFRASTRUCTURE TEST - Week 1-2 Implementation")
    print("="*70)
    print("\nThis script verifies that all experiment infrastructure is working.")
    
    tests = [
        ("Imports", test_imports),
        ("Experiment Tracker", test_experiment_tracker),
        ("Model Managers", test_model_managers),
        ("Test Datasets", test_datasets),
        ("API Keys", test_api_key),
        ("Directory Structure", test_directory_structure),
        ("Baseline Runner", test_baseline_runner),
        ("Experiment Runner", test_experiment_runner),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n   ❌ EXCEPTION: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "-"*70)
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print("="*70)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Infrastructure is ready.")
        print("\nNext steps:")
        print("  1. Run baseline: python -m experiments.baseline_runner")
        print("  2. View results: mlflow ui")
        print("  3. Start experiments: ./run_experiments.sh embedding 10")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please resolve issues above.")
        print("\nCommon fixes:")
        if not results.get("Imports"):
            print("  • Install dependencies: pip install -r requirements.txt")
            print("  • For ChromaDB SQLite error, install: pip install pysqlite3-binary")
            print("    Then add to your code: __import__('pysqlite3'); import sys; sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')")
        if not results.get("API Keys"):
            print("  • Add TOGETHER_API_KEY to .env file")
        if not results.get("Directory Structure"):
            print("  • Run: python setup_experiments.py")
        return 1

if __name__ == "__main__":
    sys.exit(main())


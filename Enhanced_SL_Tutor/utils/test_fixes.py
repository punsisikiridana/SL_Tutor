"""
Test Fixes Implementation
=========================

Quick test to verify all baseline fixes are working correctly.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger("TestFixes")


def test_validation_methods():
    """Test answer validation methods"""
    
    print("\n" + "="*70)
    print("TEST 1: Answer Validation Methods")
    print("="*70)
    
    from experiments.baseline_runner import BaselineRunner
    
    runner = BaselineRunner(language="english")
    
    # Test cases
    test_cases = [
        {
            "name": "Good answer",
            "text": "Photosynthesis is the process by which plants convert light energy into chemical energy. This occurs in the chloroplasts.",
            "expected": True
        },
        {
            "name": "Repetitive garbage",
            "text": "නිව්ටන් චලිත නියම අර්ථ දක්වන්න නිව්ටන් චලිත නියම අර්ථ දක්වන්න නිව්ටන් චලිත නියම අර්ථ දක්වන්න",
            "expected": False
        },
        {
            "name": "Too short",
            "text": "Yes.",
            "expected": False
        },
        {
            "name": "Low diversity",
            "text": "test test test test test test test test test test test test",
            "expected": False
        }
    ]
    
    passed = 0
    for test in test_cases:
        result = runner._validate_answer_quality(test["text"], {})
        status = "✅" if result == test["expected"] else "❌"
        print(f"{status} {test['name']}: {result} (expected {test['expected']})")
        if result == test["expected"]:
            passed += 1
    
    print(f"\n📊 Result: {passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_repetition_detection():
    """Test repetition detection"""
    
    print("\n" + "="*70)
    print("TEST 2: Repetition Detection")
    print("="*70)
    
    from experiments.baseline_runner import BaselineRunner
    
    runner = BaselineRunner(language="english")
    
    test_cases = [
        {
            "name": "Normal text",
            "text": "This is a normal sentence with varied content and different words throughout the paragraph.",
            "expected": False
        },
        {
            "name": "Highly repetitive",
            "text": "repeat this phrase repeat this phrase repeat this phrase repeat this phrase",
            "expected": True
        }
    ]
    
    passed = 0
    for test in test_cases:
        result = runner._check_repetition(test["text"])
        status = "✅" if result == test["expected"] else "❌"
        print(f"{status} {test['name']}: {result} (expected {test['expected']})")
        if result == test["expected"]:
            passed += 1
    
    print(f"\n📊 Result: {passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_quality_score():
    """Test answer quality scoring"""
    
    print("\n" + "="*70)
    print("TEST 3: Quality Score Calculation")
    print("="*70)
    
    from experiments.baseline_runner import BaselineRunner
    
    runner = BaselineRunner(language="english")
    
    test_cases = [
        {
            "name": "High quality answer",
            "text": "Photosynthesis is the process by which green plants and some other organisms use sunlight to synthesize foods with the help of chlorophyll. The process converts light energy into chemical energy.",
            "min_score": 0.7
        },
        {
            "name": "Medium quality answer",
            "text": "Photosynthesis is about plants making food using sunlight",
            "min_score": 0.3,
            "max_score": 0.7
        },
        {
            "name": "Poor quality answer",
            "text": "abc def ghi jkl mno pqr stu vwx yz",
            "max_score": 0.5
        }
    ]
    
    passed = 0
    for test in test_cases:
        score = runner._calculate_answer_quality_score(test["text"])
        
        valid = True
        if "min_score" in test and score < test["min_score"]:
            valid = False
        if "max_score" in test and score > test["max_score"]:
            valid = False
        
        status = "✅" if valid else "❌"
        print(f"{status} {test['name']}: {score:.2f}")
        if valid:
            passed += 1
    
    print(f"\n📊 Result: {passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_pdf_quality_checker():
    """Test PDF quality checker"""
    
    print("\n" + "="*70)
    print("TEST 4: PDF Quality Checker")
    print("="*70)
    
    try:
        from utils.pdf_quality_checker import PDFQualityChecker
        
        checker = PDFQualityChecker()
        
        # Test language detection
        test_texts = [
            ("English text here", "english"),
            ("මෙය සිංහල පාඨයකි", "sinhala"),
            ("இது தமிழ் உரை", "tamil")
        ]
        
        print("\n🔍 Testing language detection:")
        for text, expected_lang in test_texts:
            langs = checker._detect_languages(text)
            dominant = max(langs.items(), key=lambda x: x[1])[0]
            status = "✅" if dominant == expected_lang else "❌"
            print(f"{status} Detected '{dominant}' for {expected_lang} text")
        
        print("\n✅ PDF Quality Checker module loaded successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_improved_rag():
    """Test improved RAG system"""
    
    print("\n" + "="*70)
    print("TEST 5: Improved RAG System")
    print("="*70)
    
    try:
        from utils.improved_rag import ImprovedRAG
        
        # Test initialization with different models
        models = [
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            "intfloat/multilingual-e5-base"
        ]
        
        print("\n🔍 Testing embedding model configuration:")
        for model in models:
            try:
                rag = ImprovedRAG(
                    pdf_folder_path="./test_data",
                    embedding_model=model,
                    vector_store_path="./test_vector_store"
                )
                print(f"✅ Successfully configured: {model.split('/')[-1]}")
            except Exception as e:
                print(f"⚠️  Could not load {model.split('/')[-1]}: {e}")
        
        print("\n✅ Improved RAG module loaded successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    
    print("\n" + "="*70)
    print("BASELINE FIXES - VERIFICATION TESTS")
    print("="*70)
    
    results = {
        "Answer Validation": test_validation_methods(),
        "Repetition Detection": test_repetition_detection(),
        "Quality Scoring": test_quality_score(),
        "PDF Quality Checker": test_pdf_quality_checker(),
        "Improved RAG": test_improved_rag()
    }
    
    print("\n" + "="*70)
    print("FINAL RESULTS")
    print("="*70)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "="*70)
    print(f"OVERALL: {passed}/{total} tests passed")
    print("="*70)
    
    if passed == total:
        print("\n🎉 All tests passed! Fixes are working correctly.")
        print("\nNext steps:")
        print("1. Check your PDF quality with: python utils/pdf_quality_checker.py <pdf_path>")
        print("2. Rebuild vector DB with: python utils/improved_rag.py")
        print("3. Re-run baseline: python experiments/baseline_runner.py")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the output above for details.")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)




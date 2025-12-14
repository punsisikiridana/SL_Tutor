#!/usr/bin/env python3
"""
Experiment Setup Script
======================

Sets up the experiment environment and validates dependencies.
"""

import sys
import subprocess
from pathlib import Path
import os

def check_python_version():
    """Check Python version"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"   ❌ Python 3.8+ required, found {version.major}.{version.minor}")
        return False

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing requirements...")
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("   ✅ Requirements installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to install requirements: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directory structure...")
    
    base_dir = Path(__file__).parent
    
    directories = [
        base_dir / "data" / "textbooks",
        base_dir / "data" / "vector_stores" / "english",
        base_dir / "data" / "vector_stores" / "sinhala",
        base_dir / "data" / "test_datasets",
        base_dir / "experiments" / "results" / "baseline",
        base_dir / "experiments" / "results" / "embedding_comparison",
        base_dir / "experiments" / "results" / "retrieval_comparison",
        base_dir / "experiments" / "results" / "llm_comparison",
        base_dir / "mlruns",
        base_dir / "logs",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {directory.relative_to(base_dir)}")
    
    return True

def check_api_keys():
    """Check for required API keys"""
    print("\n🔑 Checking API keys...")
    
    env_file = Path(__file__).parent / ".env"
    
    if env_file.exists():
        print(f"   ✅ .env file exists")
        
        # Load and check
        from dotenv import load_dotenv
        load_dotenv(env_file)
        
        together_key = os.getenv("TOGETHER_API_KEY")
        if together_key:
            print(f"   ✅ TOGETHER_API_KEY found")
        else:
            print(f"   ⚠️  TOGETHER_API_KEY not found in .env")
            
        return True
    else:
        print(f"   ⚠️  .env file not found")
        print(f"   Creating template .env file...")
        
        env_template = """# SL Tutor Experiment Configuration
# ===================================

# Together.ai API Key (Required for LLM experiments)
TOGETHER_API_KEY=your_together_api_key_here

# Optional API Keys
OPENAI_API_KEY=your_openai_key_here
COHERE_API_KEY=your_cohere_key_here

# Data Paths
SOURCE_DATA=./data/textbooks
VECTOR_STORE=./data/vector_stores

# Default Models
EMBED_MODEL=BAAI/bge-large-en-v1.5
TOGETHER_MODEL=meta-llama/Llama-3.3-70B-Instruct-Turbo-Free
TOGETHER_TEMPERATURE=0.2
TOGETHER_MAX_TOKENS=512

# WandB (optional, for enhanced tracking)
# WANDB_API_KEY=your_wandb_key_here
# WANDB_PROJECT=sl-tutor-research
"""
        
        with open(env_file, 'w') as f:
            f.write(env_template)
        
        print(f"   ✅ Created .env template")
        print(f"   ⚠️  Please edit .env and add your TOGETHER_API_KEY")
        
        return False

def copy_textbooks():
    """Check if textbooks are available"""
    print("\n📚 Checking for textbooks...")
    
    target_textbooks = Path(__file__).parent / "data" / "textbooks"
    
    # First check if textbooks already exist in target directory
    existing = list(target_textbooks.glob("*.pdf"))
    if existing:
        print(f"   ✅ Found {len(existing)} textbooks in ./data/textbooks/")
        for pdf in existing:
            print(f"      • {pdf.name}")
        return True
    
    # If not, try to copy from source
    source_textbooks = Path(__file__).parent.parent / "Text_Books"
    
    if source_textbooks.exists():
        pdf_files = list(source_textbooks.glob("*.pdf"))
        if pdf_files:
            print(f"   Found {len(pdf_files)} PDF files in ../Text_Books")
            print(f"   Copying textbooks to ./data/textbooks...")
            import shutil
            for pdf in pdf_files:
                target = target_textbooks / pdf.name
                if not target.exists():
                    shutil.copy2(pdf, target)
                    print(f"      ✅ {pdf.name}")
            return True
        else:
            print(f"   ⚠️  No PDF files found in Text_Books directory")
            return False
    else:
        print(f"   ⚠️  Text_Books directory not found at: {source_textbooks}")
        print(f"   Please add PDF textbooks to ./data/textbooks/")
        return False

def test_imports():
    """Test critical imports"""
    print("\n🧪 Testing imports...")
    
    critical_imports = [
        ("mlflow", "MLflow"),
        ("langchain", "LangChain"),
        ("chromadb", "ChromaDB"),
        ("sentence_transformers", "Sentence Transformers"),
        ("transformers", "Transformers"),
        ("pandas", "Pandas"),
        ("numpy", "NumPy"),
    ]
    
    all_ok = True
    for module, name in critical_imports:
        try:
            __import__(module)
            print(f"   ✅ {name}")
        except ImportError:
            print(f"   ❌ {name} - not installed")
            all_ok = False
    
    return all_ok

def main():
    """Main setup function"""
    
    print("\n" + "="*70)
    print("SL TUTOR EXPERIMENT SETUP")
    print("="*70)
    
    steps = [
        ("Python Version", check_python_version),
        ("Dependencies", install_requirements),
        ("Directories", create_directories),
        ("API Keys", check_api_keys),
        ("Textbooks", copy_textbooks),
        ("Imports", test_imports),
    ]
    
    results = {}
    for step_name, step_func in steps:
        try:
            results[step_name] = step_func()
        except Exception as e:
            print(f"\n   ❌ Error in {step_name}: {e}")
            results[step_name] = False
    
    # Summary
    print("\n" + "="*70)
    print("SETUP SUMMARY")
    print("="*70)
    
    for step_name, success in results.items():
        status = "✅" if success else "❌"
        print(f"{status} {step_name}")
    
    if all(results.values()):
        print("\n🎉 Setup complete! Ready to run experiments.")
        print("\nQuick start:")
        print("  1. Add your TOGETHER_API_KEY to .env")
        print("  2. Run baseline: python -m experiments.experiment_runner --mode baseline")
        print("  3. Run experiments: python -m experiments.experiment_runner --mode all")
    else:
        print("\n⚠️  Some steps failed. Please resolve issues above.")
        print("\nManual steps:")
        if not results.get("API Keys"):
            print("  • Add TOGETHER_API_KEY to .env file")
        if not results.get("Textbooks"):
            print("  • Copy PDF textbooks to ./data/textbooks/")
        if not results.get("Dependencies"):
            print("  • Install requirements: pip install -r requirements.txt")

if __name__ == "__main__":
    main()


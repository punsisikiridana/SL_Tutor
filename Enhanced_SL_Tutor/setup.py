"""
Setup Script for Enhanced SL Tutor
==================================

Automated setup and initialization for the enhanced system.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

def print_step(step: str):
    """Print setup step"""
    print(f"🔧 {step}")

def run_command(command: str, description: str):
    """Run command with error handling"""
    print(f"   Running: {description}")
    try:
        result = subprocess.run(command.split(), capture_output=True, text=True, check=True)
        print(f"   ✅ Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed: {e}")
        print(f"   Error output: {e.stderr}")
        return False

def setup_environment():
    """Setup Python environment and dependencies"""
    
    print_step("Setting up Python environment")
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major != 3 or python_version.minor < 8:
        print(f"   ❌ Python 3.8+ required, found {python_version.major}.{python_version.minor}")
        return False
    
    print(f"   ✅ Python {python_version.major}.{python_version.minor} detected")
    
    # Install dependencies
    print_step("Installing dependencies")
    
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        return False
    
    return True

def setup_directories():
    """Create necessary directories"""
    
    print_step("Creating directory structure")
    
    directories = [
        "data/textbooks",
        "data/vector_stores/english", 
        "data/vector_stores/sinhala",
        "data/test_datasets",
        "logs",
        "experiments/results",
        "config/experiments",
        "config/presets"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Created {directory}")
    
    return True

def copy_textbooks():
    """Copy textbooks from original locations"""
    
    print_step("Copying textbooks")
    
    # Source paths
    source_paths = [
        "../Text_Books",
        "../Hugging_Face_Deployment/sl_tutor/source_data",
        "../Hugging_Face_Deployment_Sinhala/sl_tutor_sinhala/source_data"
    ]
    
    target_dir = Path("data/textbooks")
    copied_files = 0
    
    for source_path in source_paths:
        source = Path(source_path)
        if source.exists():
            for pdf_file in source.glob("*.pdf"):
                target_file = target_dir / pdf_file.name
                if not target_file.exists():
                    shutil.copy2(pdf_file, target_file)
                    copied_files += 1
                    print(f"   ✅ Copied {pdf_file.name}")
    
    print(f"   📚 Total files copied: {copied_files}")
    return copied_files > 0

def setup_environment_file():
    """Setup environment configuration file"""
    
    print_step("Setting up environment configuration")
    
    env_file = Path(".env")
    example_file = Path("env_example.txt")
    
    if not env_file.exists() and example_file.exists():
        shutil.copy2(example_file, env_file)
        print(f"   ✅ Created .env file from template")
        print(f"   ⚠️  Please edit .env file with your API keys")
        return True
    elif env_file.exists():
        print(f"   ✅ .env file already exists")
        return True
    else:
        print(f"   ❌ Could not create .env file")
        return False

def verify_setup():
    """Verify that setup was successful"""
    
    print_step("Verifying setup")
    
    checks = {
        "requirements.txt exists": Path("requirements.txt").exists(),
        ".env file exists": Path(".env").exists(),
        "data directory exists": Path("data").exists(),
        "textbooks directory has files": len(list(Path("data/textbooks").glob("*.pdf"))) > 0,
        "agents module exists": Path("agents").exists(),
        "config module exists": Path("config").exists()
    }
    
    all_passed = True
    for check, passed in checks.items():
        status_icon = "✅" if passed else "❌"
        print(f"   {status_icon} {check}")
        if not passed:
            all_passed = False
    
    return all_passed

def main():
    """Main setup function"""
    
    print("🎓 Enhanced SL Tutor - Setup Script")
    print("=" * 50)
    print("This script will set up the enhanced multi-agent RAG system.")
    print()
    
    # Check if we're in the right directory
    if not Path("agents").exists():
        print("❌ Please run this script from the Enhanced_SL_Tutor directory")
        sys.exit(1)
    
    # Run setup steps
    steps = [
        ("Environment Setup", setup_environment),
        ("Directory Creation", setup_directories),
        ("Textbook Migration", copy_textbooks),
        ("Environment Configuration", setup_environment_file),
        ("Setup Verification", verify_setup)
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        print(f"\n{'='*20} {step_name} {'='*20}")
        
        try:
            success = step_func()
            if not success:
                failed_steps.append(step_name)
        except Exception as e:
            print(f"❌ {step_name} failed with exception: {e}")
            failed_steps.append(step_name)
    
    # Summary
    print("\n" + "="*60)
    print("🎯 Setup Summary")
    print("="*60)
    
    if not failed_steps:
        print("✅ All setup steps completed successfully!")
        print("\n🚀 Next steps:")
        print("1. Edit .env file with your API keys")
        print("2. Run demo: python demo.py")
        print("3. Start web interface: python app.py")
        print("4. Run experiments: python main.py")
        
    else:
        print(f"❌ {len(failed_steps)} setup steps failed:")
        for step in failed_steps:
            print(f"   • {step}")
        
        print("\n🔧 Please resolve the issues and run setup again.")
    
    print("\n📖 For more information, see README.md")

if __name__ == "__main__":
    main()

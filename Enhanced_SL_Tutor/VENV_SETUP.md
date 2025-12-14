# Virtual Environment Setup Guide

## Why Use a Virtual Environment?

Your current setup is using Anaconda's base Python 3.8 environment, which has:
- **Outdated Python** (3.8 from 2019)
- **Dependency conflicts** (NumExpr, TorchVision, PyTorch mismatches)
- **SQLite version issues** (ChromaDB requires SQLite 3.35.0+)

A fresh virtual environment with Python 3.9+ will solve these issues.

## Quick Setup (Recommended)

### Option 1: Automated Setup Script

```bash
cd Enhanced_SL_Tutor
chmod +x setup_venv.sh
./setup_venv.sh
```

This will:
1. ✅ Create a Python 3.9 virtual environment
2. ✅ Install all dependencies with correct versions
3. ✅ Fix the SQLite issue for ChromaDB
4. ✅ Test all imports

### Option 2: Manual Setup

```bash
cd Enhanced_SL_Tutor

# Create virtual environment
/opt/homebrew/bin/python3.9 -m venv venv

# Activate it
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt

# Fix SQLite for ChromaDB
pip install pysqlite3-binary
```

## Using the Virtual Environment

### Activate
```bash
cd Enhanced_SL_Tutor
source venv/bin/activate
```

You'll see `(venv)` in your prompt.

### Run Tests
```bash
python test_infrastructure.py
```

### Run Experiments
```bash
python -m experiments.baseline_runner
```

### Deactivate
```bash
deactivate
```

## Fixing ChromaDB SQLite Issue

If you still get SQLite errors with ChromaDB, add this at the start of your Python scripts:

```python
# Fix SQLite version for ChromaDB
try:
    __import__('pysqlite3')
    import sys
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass
```

## Benefits of Python 3.9

- ✅ **Modern features**: Dictionary merge operators, type hints improvements
- ✅ **Better performance**: ~10-15% faster than Python 3.8
- ✅ **Updated SQLite**: Ships with SQLite 3.35.0+
- ✅ **Better dependency support**: Most ML libraries well-tested on 3.9
- ✅ **Security updates**: 3.8 enters security-only mode in 2024

## Verifying Setup

After setup, verify everything works:

```bash
source venv/bin/activate
python test_infrastructure.py
```

Expected output:
```
✅ PASS - Imports
✅ PASS - Experiment Tracker
✅ PASS - Model Managers
✅ PASS - Test Datasets
✅ PASS - API Keys
✅ PASS - Directory Structure
✅ PASS - Baseline Runner
✅ PASS - Experiment Runner

Results: 8/8 tests passed (100%)
🎉 ALL TESTS PASSED!
```

## Troubleshooting

### Issue: ChromaDB still fails
**Solution**: Install pysqlite3-binary and add the fix code above

### Issue: PyTorch/TorchVision mismatch
**Solution**: Reinstall both together:
```bash
pip uninstall torch torchvision -y
pip install torch torchvision
```

### Issue: Transformers/Tokenizers errors
**Solution**: Clear cache and reinstall:
```bash
pip install --upgrade --force-reinstall transformers tokenizers
```

### Issue: Virtual environment activation fails
**Solution**: Make sure you're in the Enhanced_SL_Tutor directory:
```bash
cd /Users/punsisikiridana/Documents/University_Education/MSc/SEMESTER_4/MSc_Research_Project/SL_Tutor/Enhanced_SL_Tutor
source venv/bin/activate
```

## Next Steps

Once your virtual environment is set up and tests pass:

1. **Run Baseline**: `python -m experiments.baseline_runner`
2. **View Results**: `mlflow ui` (open http://localhost:5000)
3. **Start Experiments**: Follow the experiment plan
4. **Compare Systems**: Use the evaluation framework

## IDE Configuration

### VS Code
Add to `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python"
}
```

### PyCharm
1. File → Settings → Project → Python Interpreter
2. Add Interpreter → Existing
3. Select: `Enhanced_SL_Tutor/venv/bin/python`

### Cursor
The IDE should auto-detect the virtual environment when activated.


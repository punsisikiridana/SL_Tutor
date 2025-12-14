#!/bin/bash
# Setup Virtual Environment for Enhanced SL Tutor
# This script creates a clean Python 3.9 virtual environment

set -e  # Exit on error

echo "=========================================="
echo "Enhanced SL Tutor - Virtual Environment Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

VENV_DIR="venv"
PYTHON_BIN="/opt/homebrew/bin/python3.9"

# Check if Python 3.9 is available
if [ ! -f "$PYTHON_BIN" ]; then
    echo -e "${YELLOW}⚠️  Python 3.9 not found at $PYTHON_BIN${NC}"
    echo "Trying to find any Python 3.9..."
    PYTHON_BIN=$(which python3.9 2>/dev/null || echo "")
    if [ -z "$PYTHON_BIN" ]; then
        echo -e "${YELLOW}Python 3.9 not found. Install it first:${NC}"
        echo "  brew install python@3.9"
        exit 1
    fi
fi

echo -e "${BLUE}Using Python:${NC} $PYTHON_BIN"
$PYTHON_BIN --version
echo ""

# Remove old venv if exists
if [ -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}Removing existing virtual environment...${NC}"
    rm -rf "$VENV_DIR"
fi

# Create virtual environment
echo -e "${BLUE}Creating virtual environment...${NC}"
$PYTHON_BIN -m venv "$VENV_DIR"
echo -e "${GREEN}✅ Virtual environment created${NC}"
echo ""

# Activate and upgrade pip
echo -e "${BLUE}Activating virtual environment...${NC}"
source "$VENV_DIR/bin/activate"

echo -e "${BLUE}Upgrading pip, setuptools, and wheel...${NC}"
pip install --upgrade pip setuptools wheel
echo -e "${GREEN}✅ Base tools upgraded${NC}"
echo ""

# Install dependencies
echo -e "${BLUE}Installing project dependencies...${NC}"
echo "This may take a few minutes..."
echo ""

# Install core dependencies first
pip install mlflow==2.9.2
pip install langchain==0.1.0
pip install sentence-transformers==2.2.2
pip install together==0.2.7

# Install data science packages
pip install pandas numpy scikit-learn

# Install transformers and torch
pip install transformers torch torchvision

# Install vector stores (ChromaDB with SQLite fix)
pip install pysqlite3-binary
pip install chromadb
pip install faiss-cpu

# Install other dependencies
pip install python-dotenv tqdm rich pypdf

echo ""
echo -e "${GREEN}✅ All dependencies installed!${NC}"
echo ""

# Create Python script to fix SQLite for ChromaDB
cat > fix_sqlite.py << 'EOF'
"""Fix SQLite version for ChromaDB"""
try:
    __import__('pysqlite3')
    import sys
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass  # pysqlite3 not available, use system sqlite3
EOF

echo -e "${BLUE}Testing installation...${NC}"
python -c "
import sys
print(f'Python version: {sys.version}')
print('Testing imports...')

# Fix SQLite before importing chromadb
exec(open('fix_sqlite.py').read())

try:
    import mlflow
    print('✅ MLflow')
except Exception as e:
    print(f'❌ MLflow: {e}')

try:
    import langchain
    print('✅ LangChain')
except Exception as e:
    print(f'❌ LangChain: {e}')

try:
    import chromadb
    print('✅ ChromaDB')
except Exception as e:
    print(f'❌ ChromaDB: {e}')

try:
    import sentence_transformers
    print('✅ Sentence Transformers')
except Exception as e:
    print(f'❌ Sentence Transformers: {e}')

try:
    import torch
    print('✅ PyTorch')
except Exception as e:
    print(f'❌ PyTorch: {e}')
"

echo ""
echo -e "${GREEN}=========================================="
echo "✅ Setup Complete!"
echo "==========================================${NC}"
echo ""
echo -e "${BLUE}To activate the virtual environment:${NC}"
echo "  source venv/bin/activate"
echo ""
echo -e "${BLUE}To deactivate:${NC}"
echo "  deactivate"
echo ""
echo -e "${BLUE}To run tests:${NC}"
echo "  source venv/bin/activate"
echo "  python test_infrastructure.py"
echo ""


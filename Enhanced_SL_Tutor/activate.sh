#!/bin/bash
# Quick activation script for Enhanced SL Tutor virtual environment

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Enhanced SL Tutor - Activate${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run setup first:"
    echo "  ./setup_venv.sh"
    exit 1
fi

# Activate
echo -e "${GREEN}✅ Activating virtual environment...${NC}"
source venv/bin/activate

# Show status
echo ""
echo -e "${GREEN}✅ Virtual environment activated!${NC}"
echo ""
echo "Python: $(python --version)"
echo "Location: $(which python)"
echo ""
echo -e "${BLUE}Quick commands:${NC}"
echo "  • Test: python test_infrastructure.py"
echo "  • Baseline: python -m experiments.baseline_runner"
echo "  • MLflow UI: mlflow ui"
echo "  • Deactivate: deactivate"
echo ""


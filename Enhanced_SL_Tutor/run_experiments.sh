#!/bin/bash
# Experiment Execution Script
# ===========================
# Convenience script for running all research experiments

set -e  # Exit on error

echo "=================================="
echo "SL Tutor Research Experiments"
echo "=================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Run: python setup_experiments.py first"
    exit 1
fi

# Function to run experiment and show status
run_experiment() {
    local mode=$1
    local sample_size=$2
    local description=$3
    
    echo ""
    echo "🔬 $description"
    echo "   Mode: $mode, Sample: $sample_size"
    echo "   $(date)"
    echo ""
    
    python -m experiments.experiment_runner --mode "$mode" --sample-size "$sample_size"
    
    if [ $? -eq 0 ]; then
        echo "   ✅ Success"
    else
        echo "   ❌ Failed"
        return 1
    fi
}

# Parse command line arguments
MODE=${1:-"baseline"}
SAMPLE_SIZE=${2:-"10"}

case $MODE in
    baseline)
        echo "Running baseline evaluation..."
        python -m experiments.baseline_runner
        ;;
    
    embedding)
        run_experiment "embedding" "$SAMPLE_SIZE" "Embedding Model Comparison"
        ;;
    
    retrieval)
        run_experiment "retrieval" "$SAMPLE_SIZE" "Retrieval Strategy Comparison"
        ;;
    
    llm)
        run_experiment "llm" "$SAMPLE_SIZE" "LLM Model Comparison"
        ;;
    
    quick)
        echo "Running quick test suite (sample size: 5)..."
        run_experiment "baseline" "5" "Quick Baseline"
        run_experiment "embedding" "5" "Quick Embedding Test"
        ;;
    
    all)
        echo "Running ALL experiments (this will take time)..."
        echo "Press Ctrl+C within 5 seconds to cancel..."
        sleep 5
        
        run_experiment "baseline" "" "Full Baseline Evaluation"
        run_experiment "embedding" "$SAMPLE_SIZE" "Embedding Comparison"
        run_experiment "retrieval" "$SAMPLE_SIZE" "Retrieval Comparison"
        
        echo ""
        echo "⚠️  LLM experiments use paid API - Run separately to control costs"
        echo "   Run: ./run_experiments.sh llm 5"
        ;;
    
    view)
        echo "Starting MLflow UI..."
        mlflow ui --backend-store-uri file:./mlruns
        ;;
    
    *)
        echo "Usage: ./run_experiments.sh [mode] [sample_size]"
        echo ""
        echo "Modes:"
        echo "  baseline  - Run baseline evaluation"
        echo "  embedding - Test embedding models"
        echo "  retrieval - Test retrieval strategies"
        echo "  llm       - Test LLM models (uses budget!)"
        echo "  quick     - Quick test (sample=5)"
        echo "  all       - Run all experiments"
        echo "  view      - Open MLflow UI"
        echo ""
        echo "Examples:"
        echo "  ./run_experiments.sh baseline"
        echo "  ./run_experiments.sh embedding 10"
        echo "  ./run_experiments.sh quick"
        echo "  ./run_experiments.sh view"
        exit 1
        ;;
esac

echo ""
echo "=================================="
echo "✅ Experiments Complete"
echo "=================================="
echo ""
echo "View results:"
echo "  ./run_experiments.sh view"
echo ""
echo "Or check:"
echo "  experiments/results/"


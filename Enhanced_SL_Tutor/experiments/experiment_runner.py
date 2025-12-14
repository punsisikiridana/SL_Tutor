"""
Experiment Runner
================

Automated experiment execution for systematic model and configuration testing.
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys
from datetime import datetime
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.experiment_tracker import ExperimentManager, ExperimentConfig
from models.llm_manager import LLMManager, ModelConfig
from models.embedding_manager import EmbeddingManager, EmbeddingConfig
from data.test_datasets import load_test_dataset, get_questions


class ExperimentRunner:
    """
    Runs systematic experiments across different configurations.
    
    Supports:
    - Embedding model experiments
    - Retrieval strategy experiments  
    - Chunking experiments
    - LLM model experiments
    - Prompt engineering experiments
    - Translation experiments
    """
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize experiment runner.
        
        Args:
            output_dir: Directory for experiment outputs
        """
        self.logger = logging.getLogger("ExperimentRunner")
        
        # Set up experiment manager
        self.experiment_manager = ExperimentManager(use_wandb=False)
        
        # Output directory
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = Path(__file__).parent / "results"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load test datasets
        self.english_questions = get_questions(load_test_dataset("science_g11_english_qa.json"))
        try:
            self.sinhala_questions = get_questions(load_test_dataset("science_g11_sinhala_qa.json"))
        except:
            self.sinhala_questions = []
        
        self.logger.info(f"Loaded {len(self.english_questions)} English questions")
        self.logger.info(f"Loaded {len(self.sinhala_questions)} Sinhala questions")
    
    async def run_embedding_experiments(self, 
                                       embedding_models: List[str],
                                       sample_size: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Run experiments comparing different embedding models.
        
        Args:
            embedding_models: List of embedding model keys to test
            sample_size: Number of questions to test (None = all)
            
        Returns:
            List of experiment results
        """
        self.logger.info(f"Starting embedding model experiments: {len(embedding_models)} models")
        
        results = []
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        
        for model_key in embedding_models:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"Testing embedding model: {model_key}")
            self.logger.info(f"{'='*60}")
            
            try:
                # Create experiment configuration
                config = ExperimentConfig(
                    experiment_name="embedding_comparison",
                    run_name=f"embed_{model_key}",
                    embedding_model=EmbeddingManager.get_model_full_name(model_key),
                    retrieval_strategy="semantic",
                    chunk_size=500,
                    chunk_overlap=0,
                    llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                    llm_temperature=0.2,
                    llm_max_tokens=512
                )
                
                # Run experiment
                result = await self._run_single_experiment(config, test_questions)
                results.append(result)
                
                self.logger.info(f"✅ Completed {model_key}: MRR = {result['metrics'].get('mrr', 0):.4f}")
                
            except Exception as e:
                self.logger.error(f"❌ Failed {model_key}: {e}")
                continue
        
        # Save comparison results
        self._save_comparison_results(results, "embedding_comparison")
        
        return results
    
    async def run_retrieval_experiments(self,
                                       retrieval_strategies: List[str],
                                       sample_size: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Run experiments comparing different retrieval strategies.
        
        Args:
            retrieval_strategies: List of strategies ('semantic', 'bm25', 'hybrid', 'hybrid_rerank')
            sample_size: Number of questions to test
            
        Returns:
            List of experiment results
        """
        self.logger.info(f"Starting retrieval strategy experiments: {len(retrieval_strategies)} strategies")
        
        results = []
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        
        for strategy in retrieval_strategies:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"Testing retrieval strategy: {strategy}")
            self.logger.info(f"{'='*60}")
            
            try:
                config = ExperimentConfig(
                    experiment_name="retrieval_comparison",
                    run_name=f"retrieval_{strategy}",
                    embedding_model="BAAI/bge-large-en-v1.5",  # Use best from embedding experiments
                    retrieval_strategy=strategy,
                    chunk_size=500,
                    chunk_overlap=0,
                    llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                    llm_temperature=0.2,
                    llm_max_tokens=512,
                    reranker="cross-encoder/ms-marco-MiniLM-L-6-v2" if "rerank" in strategy else None
                )
                
                result = await self._run_single_experiment(config, test_questions)
                results.append(result)
                
                self.logger.info(f"✅ Completed {strategy}")
                
            except Exception as e:
                self.logger.error(f"❌ Failed {strategy}: {e}")
                continue
        
        self._save_comparison_results(results, "retrieval_comparison")
        
        return results
    
    async def run_llm_experiments(self,
                                 llm_models: List[str],
                                 sample_size: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Run experiments comparing different LLM models.
        
        Args:
            llm_models: List of LLM model keys to test
            sample_size: Number of questions to test
            
        Returns:
            List of experiment results
        """
        self.logger.info(f"Starting LLM model experiments: {len(llm_models)} models")
        
        results = []
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        
        for model_key in llm_models:
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"Testing LLM model: {model_key}")
            self.logger.info(f"{'='*60}")
            
            try:
                config = ExperimentConfig(
                    experiment_name="llm_comparison",
                    run_name=f"llm_{model_key}",
                    embedding_model="BAAI/bge-large-en-v1.5",
                    retrieval_strategy="hybrid",  # Use best from retrieval experiments
                    chunk_size=500,
                    chunk_overlap=0,
                    llm_model=LLMManager.get_model_full_name(model_key),
                    llm_temperature=0.2,
                    llm_max_tokens=512
                )
                
                result = await self._run_single_experiment(config, test_questions)
                results.append(result)
                
                cost = result.get('cost', 0)
                self.logger.info(f"✅ Completed {model_key}: Cost = ${cost:.4f}")
                
            except Exception as e:
                self.logger.error(f"❌ Failed {model_key}: {e}")
                continue
        
        self._save_comparison_results(results, "llm_comparison")
        
        return results
    
    async def run_chunking_experiments(self,
                                      chunk_configs: List[Dict[str, int]],
                                      sample_size: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Run experiments comparing different chunking configurations.
        
        Args:
            chunk_configs: List of dicts with 'chunk_size' and 'chunk_overlap'
            sample_size: Number of questions to test
            
        Returns:
            List of experiment results
        """
        self.logger.info(f"Starting chunking experiments: {len(chunk_configs)} configurations")
        
        results = []
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        
        for chunk_config in chunk_configs:
            chunk_size = chunk_config['chunk_size']
            chunk_overlap = chunk_config['chunk_overlap']
            
            self.logger.info(f"\n{'='*60}")
            self.logger.info(f"Testing chunk_size={chunk_size}, overlap={chunk_overlap}")
            self.logger.info(f"{'='*60}")
            
            try:
                config = ExperimentConfig(
                    experiment_name="chunking_comparison",
                    run_name=f"chunk_{chunk_size}_overlap_{chunk_overlap}",
                    embedding_model="BAAI/bge-large-en-v1.5",
                    retrieval_strategy="hybrid",
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap,
                    llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                    llm_temperature=0.2,
                    llm_max_tokens=512
                )
                
                result = await self._run_single_experiment(config, test_questions)
                results.append(result)
                
                self.logger.info(f"✅ Completed chunk_size={chunk_size}")
                
            except Exception as e:
                self.logger.error(f"❌ Failed: {e}")
                continue
        
        self._save_comparison_results(results, "chunking_comparison")
        
        return results
    
    async def _run_single_experiment(self, 
                                     config: ExperimentConfig,
                                     test_questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run a single experiment configuration.
        
        Args:
            config: Experiment configuration
            test_questions: Test questions to evaluate
            
        Returns:
            Experiment result dictionary
        """
        
        # This is a placeholder that will be replaced with actual RAG evaluation
        # For now, return mock results to test the infrastructure
        
        self.logger.warning("Running mock experiment (RAG integration pending)")
        
        # Simulate some processing
        await asyncio.sleep(0.1)
        
        # Mock metrics
        metrics = {
            "precision_at_1": 0.75,
            "precision_at_3": 0.82,
            "recall_at_3": 0.68,
            "mrr": 0.79,
            "bleu_score": 0.45,
            "rouge_l": 0.52,
            "avg_latency_ms": 850.0,
        }
        
        # Mock query results
        query_results = [
            {
                "question_id": q["id"],
                "question": q["question"],
                "answer": "Mock answer for testing infrastructure",
                "retrieved_docs": 3,
                "latency_ms": 850.0
            }
            for q in test_questions[:3]  # Just first 3 for mock
        ]
        
        cost = 0.01  # Mock cost
        
        return {
            "config": config,
            "metrics": metrics,
            "query_results": query_results,
            "cost": cost
        }
    
    def _save_comparison_results(self, results: List[Dict[str, Any]], comparison_name: str):
        """Save comparison results to JSON"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{comparison_name}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        # Extract key data for comparison
        comparison_data = {
            "comparison_name": comparison_name,
            "timestamp": datetime.now().isoformat(),
            "num_experiments": len(results),
            "results": [
                {
                    "run_name": r["config"].run_name,
                    "metrics": r["metrics"],
                    "cost": r.get("cost", 0),
                }
                for r in results
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(comparison_data, f, indent=2)
        
        self.logger.info(f"Saved comparison results to {filepath}")
        
        # Also create a CSV for easy viewing
        self._create_comparison_csv(results, comparison_name)
    
    def _create_comparison_csv(self, results: List[Dict[str, Any]], comparison_name: str):
        """Create CSV comparison table"""
        import pandas as pd
        
        rows = []
        for r in results:
            config = r["config"]
            metrics = r["metrics"]
            
            row = {
                "Run Name": config.run_name,
                "Embedding": config.embedding_model.split("/")[-1],
                "Retrieval": config.retrieval_strategy,
                "Chunk Size": config.chunk_size,
                "LLM": config.llm_model.split("/")[-1],
                **metrics,
                "Cost ($)": r.get("cost", 0)
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_path = self.output_dir / f"{comparison_name}_{timestamp}.csv"
        df.to_csv(csv_path, index=False)
        
        self.logger.info(f"Saved CSV comparison to {csv_path}")


async def run_week1_baseline():
    """Run Week 1-2 baseline experiments"""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("\n" + "="*70)
    print("WEEK 1-2: BASELINE EXPERIMENTS")
    print("="*70)
    
    runner = ExperimentRunner()
    
    print("\n📊 Running baseline evaluation on current system...")
    print("This establishes performance benchmarks for comparison.\n")
    
    # Import and run baseline
    from experiments.baseline_runner import BaselineRunner
    
    # English baseline
    print("1️⃣  English Baseline Evaluation")
    print("-" * 40)
    en_runner = BaselineRunner(language="english")
    en_metrics, en_results, en_cost = await en_runner.run_baseline_evaluation()
    en_runner.save_results(en_metrics, en_results)
    
    print("\n✅ English Results:")
    for key, value in list(en_metrics.items())[:8]:  # Show first 8 metrics
        print(f"   • {key}: {value:.4f}")
    print(f"   • Estimated cost: ${en_cost:.4f}")
    
    # Sinhala baseline
    if runner.sinhala_questions:
        print("\n2️⃣  Sinhala Baseline Evaluation")
        print("-" * 40)
        si_runner = BaselineRunner(language="sinhala")
        si_metrics, si_results, si_cost = await si_runner.run_baseline_evaluation()
        si_runner.save_results(si_metrics, si_results)
        
        print("\n✅ Sinhala Results:")
        for key, value in list(si_metrics.items())[:8]:
            print(f"   • {key}: {value:.4f}")
        print(f"   • Estimated cost: ${si_cost:.4f}")
    
    print("\n" + "="*70)
    print("✅ BASELINE EXPERIMENTS COMPLETE")
    print("="*70)
    print("\nBaseline metrics saved. Ready for comparative experiments!")
    print("\nNext: Run embedding model experiments with:")
    print("  python -m experiments.experiment_runner --mode embedding")


async def run_week3_embedding():
    """Run Week 3 embedding and retrieval experiments"""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("\n" + "="*70)
    print("WEEK 3: EMBEDDING & RETRIEVAL EXPERIMENTS")
    print("="*70)
    
    runner = ExperimentRunner()
    
    # Test embedding models
    embedding_models = [
        "bge-large-en",
        "bge-base-en",
        "bge-small-en",
        "e5-large",
        "e5-base",
        "multilingual-e5-large",
        "paraphrase-multilingual-mpnet"
    ]
    
    print(f"\n🔬 Testing {len(embedding_models)} embedding models...")
    results = await runner.run_embedding_experiments(
        embedding_models,
        sample_size=10  # Use subset for testing
    )
    
    print(f"\n✅ Tested {len(results)} embedding models")
    
    # Test retrieval strategies
    retrieval_strategies = [
        "semantic",
        "bm25", 
        "hybrid",
        "hybrid_rerank"
    ]
    
    print(f"\n🔬 Testing {len(retrieval_strategies)} retrieval strategies...")
    results = await runner.run_retrieval_experiments(
        retrieval_strategies,
        sample_size=10
    )
    
    print(f"\n✅ Tested {len(results)} retrieval strategies")
    
    print("\n" + "="*70)
    print("✅ WEEK 3 EXPERIMENTS COMPLETE")
    print("="*70)


async def main():
    """Main experiment runner"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Run SL Tutor experiments")
    parser.add_argument("--mode", choices=["baseline", "embedding", "retrieval", "llm", "chunking", "all"],
                       default="baseline", help="Experiment mode to run")
    parser.add_argument("--sample-size", type=int, default=None, 
                       help="Number of test questions (None = all)")
    
    args = parser.parse_args()
    
    if args.mode == "baseline":
        await run_week1_baseline()
    elif args.mode == "embedding":
        await run_week3_embedding()
    elif args.mode == "all":
        await run_week1_baseline()
        await run_week3_embedding()
        # Add more as implemented
    else:
        print(f"Mode '{args.mode}' not yet implemented")


if __name__ == "__main__":
    asyncio.run(main())


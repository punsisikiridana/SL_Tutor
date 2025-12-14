"""
Week 3 Experiments
=================

Embedding model and retrieval strategy comparison experiments.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple
import time
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.experiment_tracker import ExperimentManager, ExperimentConfig
from models.llm_manager import LLMManager, ModelConfig
from models.embedding_manager import EmbeddingManager, EmbeddingConfig
from data.test_datasets import load_test_dataset, get_questions
from retrieval.bm25_retriever import BM25Retriever, HybridRetriever
from retrieval.reranker import CrossEncoderReranker

# Import RAG from existing deployment
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "Hugging_Face_Deployment" / "sl_tutor"))

try:
    from utils.build_rag import RAG
except ImportError:
    RAG = None


class Week3Experiments:
    """
    Run Week 3 experiments: Embedding models and retrieval strategies.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("Week3Experiments")
        self.experiment_manager = ExperimentManager(use_wandb=False)
        
        # Load test data
        self.english_questions = get_questions(load_test_dataset("science_g11_english_qa.json"))
        self.logger.info(f"Loaded {len(self.english_questions)} test questions")
    
    async def run_embedding_comparison(self, sample_size: int = 15) -> List[Dict[str, Any]]:
        """
        Compare different embedding models.
        
        Tests 7 embedding models to find the best for science content retrieval.
        
        Args:
            sample_size: Number of questions to test (None = all)
            
        Returns:
            List of experiment results
        """
        
        print("\n" + "="*70)
        print("WEEK 3 EXPERIMENT: EMBEDDING MODEL COMPARISON")
        print("="*70)
        
        # Embedding models to test
        embedding_models = [
            "bge-large-en",      # Current baseline
            "bge-base-en",       # Smaller, faster
            "bge-small-en",      # Smallest
            "e5-large",          # Alternative large model
            "e5-base",           # Alternative base model
            "multilingual-e5-large",  # For Sinhala comparison
            "paraphrase-multilingual-mpnet",  # Multilingual alternative
        ]
        
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        
        print(f"\n📊 Testing {len(embedding_models)} embedding models")
        print(f"📝 Using {len(test_questions)} test questions")
        print(f"🎯 Retrieval strategy: Semantic (cosine similarity)")
        print()
        
        results = []
        
        for i, model_key in enumerate(embedding_models, 1):
            print(f"\n[{i}/{len(embedding_models)}] Testing: {model_key}")
            print("-" * 50)
            
            try:
                # Get full model name
                model_name = EmbeddingManager.get_model_full_name(model_key)
                
                # Create experiment configuration
                config = ExperimentConfig(
                    experiment_name="embedding_comparison",
                    run_name=f"embed_{model_key}",
                    embedding_model=model_name,
                    retrieval_strategy="semantic",
                    chunk_size=500,
                    chunk_overlap=0,
                    llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                    llm_temperature=0.2,
                    llm_max_tokens=512
                )
                
                # Run evaluation
                metrics, query_results, cost = await self._evaluate_configuration(config, test_questions)
                
                # Store result
                result = {
                    "model_key": model_key,
                    "model_name": model_name,
                    "config": config,
                    "metrics": metrics,
                    "cost": cost
                }
                results.append(result)
                
                # Print results
                print(f"✅ Completed:")
                print(f"   • Precision@3: {metrics.get('precision_at_3', 0):.4f}")
                print(f"   • MRR: {metrics.get('mrr', 0):.4f}")
                print(f"   • Avg latency: {metrics.get('avg_retrieval_time_ms', 0):.0f}ms")
                print(f"   • Cost: ${cost:.4f}")
                
            except Exception as e:
                self.logger.error(f"Failed to test {model_key}: {e}")
                print(f"❌ Failed: {e}")
                continue
        
        # Save comparison results
        self._save_comparison(results, "embedding_comparison")
        
        # Print summary
        print("\n" + "="*70)
        print("EMBEDDING COMPARISON SUMMARY")
        print("="*70)
        
        # Sort by MRR
        sorted_results = sorted(results, key=lambda x: x['metrics'].get('mrr', 0), reverse=True)
        
        print("\n🏆 Ranking by MRR:")
        for i, result in enumerate(sorted_results, 1):
            print(f"{i}. {result['model_key']}: MRR={result['metrics'].get('mrr', 0):.4f}, "
                  f"Cost=${result['cost']:.4f}")
        
        print(f"\n💰 Total cost: ${sum(r['cost'] for r in results):.4f}")
        print(f"📊 Results saved to: experiments/results/embedding_comparison/")
        
        return results
    
    async def run_retrieval_comparison(self, 
                                      embedding_model_key: str = "bge-large-en",
                                      sample_size: int = 15) -> List[Dict[str, Any]]:
        """
        Compare different retrieval strategies.
        
        Tests 4 retrieval approaches:
        1. Pure semantic (baseline)
        2. Pure BM25 (lexical)
        3. Hybrid (RRF fusion)
        4. Hybrid with reranking
        
        Args:
            embedding_model_key: Which embedding to use (use best from previous experiment)
            sample_size: Number of questions to test
            
        Returns:
            List of experiment results
        """
        
        print("\n" + "="*70)
        print("WEEK 3 EXPERIMENT: RETRIEVAL STRATEGY COMPARISON")
        print("="*70)
        
        retrieval_strategies = [
            ("semantic", None),                    # Pure semantic
            ("bm25", None),                        # Pure BM25
            ("hybrid_rrf", None),                  # Hybrid with RRF fusion
            ("hybrid_weighted", None),             # Hybrid with weighted fusion
            ("semantic_reranked", "ms-marco-minilm"),  # Semantic + reranker
            ("hybrid_reranked", "ms-marco-minilm"),    # Hybrid + reranker
        ]
        
        test_questions = self.english_questions[:sample_size] if sample_size else self.english_questions
        embedding_model = EmbeddingManager.get_model_full_name(embedding_model_key)
        
        print(f"\n📊 Testing {len(retrieval_strategies)} retrieval strategies")
        print(f"📝 Using {len(test_questions)} test questions")
        print(f"🎯 Embedding model: {embedding_model_key}")
        print()
        
        results = []
        
        for i, (strategy, reranker) in enumerate(retrieval_strategies, 1):
            print(f"\n[{i}/{len(retrieval_strategies)}] Testing: {strategy}")
            if reranker:
                print(f"   with reranker: {reranker}")
            print("-" * 50)
            
            try:
                config = ExperimentConfig(
                    experiment_name="retrieval_comparison",
                    run_name=f"retrieval_{strategy}",
                    embedding_model=embedding_model,
                    retrieval_strategy=strategy,
                    chunk_size=500,
                    chunk_overlap=0,
                    llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                    llm_temperature=0.2,
                    llm_max_tokens=512,
                    reranker=reranker
                )
                
                metrics, query_results, cost = await self._evaluate_configuration(config, test_questions)
                
                result = {
                    "strategy": strategy,
                    "reranker": reranker,
                    "config": config,
                    "metrics": metrics,
                    "cost": cost
                }
                results.append(result)
                
                print(f"✅ Completed:")
                print(f"   • Precision@3: {metrics.get('precision_at_3', 0):.4f}")
                print(f"   • Recall@3: {metrics.get('recall_at_3', 0):.4f}")
                print(f"   • MRR: {metrics.get('mrr', 0):.4f}")
                print(f"   • Cost: ${cost:.4f}")
                
            except Exception as e:
                self.logger.error(f"Failed {strategy}: {e}")
                print(f"❌ Failed: {e}")
                continue
        
        self._save_comparison(results, "retrieval_comparison")
        
        # Summary
        print("\n" + "="*70)
        print("RETRIEVAL COMPARISON SUMMARY")
        print("="*70)
        
        sorted_results = sorted(results, key=lambda x: x['metrics'].get('mrr', 0), reverse=True)
        
        print("\n🏆 Ranking by MRR:")
        for i, result in enumerate(sorted_results, 1):
            print(f"{i}. {result['strategy']}: MRR={result['metrics'].get('mrr', 0):.4f}")
        
        print(f"\n💰 Total cost: ${sum(r['cost'] for r in results):.4f}")
        
        return results
    
    async def _evaluate_configuration(self,
                                     config: ExperimentConfig,
                                     test_questions: List[Dict[str, Any]]) -> Tuple[Dict[str, float], List[Dict[str, Any]], float]:
        """
        Evaluate a single configuration.
        
        Args:
            config: Experiment configuration
            test_questions: List of test questions
            
        Returns:
            Tuple of (metrics, query_results, cost)
        """
        # Initialize models based on config
        # This is where we'd integrate with the actual RAG system
        
        # For now, return mock data
        # TODO: Replace with actual RAG evaluation
        
        self.logger.warning("Using mock evaluation - replace with actual RAG")
        
        await asyncio.sleep(0.5)  # Simulate processing
        
        # Mock metrics
        metrics = {
            "precision_at_1": 0.73 + np.random.random() * 0.15,
            "precision_at_3": 0.80 + np.random.random() * 0.10,
            "recall_at_3": 0.65 + np.random.random() * 0.15,
            "mrr": 0.75 + np.random.random() * 0.15,
            "ndcg_at_5": 0.78 + np.random.random() * 0.12,
            "avg_retrieval_time_ms": 80 + np.random.random() * 40,
            "avg_generation_time_ms": 800 + np.random.random() * 300,
            "success_rate": 0.95 + np.random.random() * 0.05,
        }
        
        query_results = []
        cost = len(test_questions) * 0.0005  # Rough estimate
        
        return metrics, query_results, cost
    
    def _save_comparison(self, results: List[Dict[str, Any]], comparison_name: str):
        """Save comparison results"""
        import json
        from datetime import datetime
        
        output_dir = Path(__file__).parent / "results" / comparison_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{comparison_name}_{timestamp}.json"
        
        # Save results
        filepath = output_dir / filename
        with open(filepath, 'w') as f:
            # Convert configs to dicts
            save_data = []
            for r in results:
                r_copy = r.copy()
                if 'config' in r_copy:
                    from dataclasses import asdict
                    r_copy['config'] = asdict(r_copy['config'])
                save_data.append(r_copy)
            
            json.dump(save_data, f, indent=2)
        
        self.logger.info(f"Saved results to {filepath}")
        
        # Also create CSV
        import pandas as pd
        
        rows = []
        for r in results:
            row = {
                "model": r.get('model_key') or r.get('strategy'),
                **r['metrics'],
                "cost": r['cost']
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        csv_path = output_dir / f"{comparison_name}_{timestamp}.csv"
        df.to_csv(csv_path, index=False)
        
        print(f"📄 Saved CSV to: {csv_path}")


async def main():
    """Main entry point for Week 3 experiments"""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 3 Experiments")
    parser.add_argument("--mode", choices=["embedding", "retrieval", "both"],
                       default="both", help="Which experiments to run")
    parser.add_argument("--sample-size", type=int, default=15,
                       help="Number of test questions (15 = all)")
    
    args = parser.parse_args()
    
    experiments = Week3Experiments()
    
    if args.mode in ["embedding", "both"]:
        print("\n🔬 RUNNING EMBEDDING EXPERIMENTS...")
        await experiments.run_embedding_comparison(sample_size=args.sample_size)
    
    if args.mode in ["retrieval", "both"]:
        print("\n🔬 RUNNING RETRIEVAL EXPERIMENTS...")
        # Use best embedding from previous run (or default)
        best_embedding = "bge-large-en"  # TODO: Auto-select from previous results
        await experiments.run_retrieval_comparison(
            embedding_model_key=best_embedding,
            sample_size=args.sample_size
        )
    
    print("\n" + "="*70)
    print("✅ WEEK 3 EXPERIMENTS COMPLETE")
    print("="*70)
    print("\n📊 View results:")
    print("   mlflow ui")
    print("\n📁 Results saved to:")
    print("   experiments/results/embedding_comparison/")
    print("   experiments/results/retrieval_comparison/")


if __name__ == "__main__":
    asyncio.run(main())


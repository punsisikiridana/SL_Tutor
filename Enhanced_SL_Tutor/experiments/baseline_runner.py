"""
Baseline Runner
==============

Evaluates the current baseline system (HuggingFace deployment) to establish
performance benchmarks for comparison with experimental configurations.
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
import logging
import sys
import json
import csv
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.test_datasets import load_test_dataset, get_questions
from evaluation.metrics import EvaluationMetrics
from experiments.experiment_tracker import ExperimentTracker, ExperimentConfig
from integration.baseline_wrapper import get_baseline_rag


class BaselineRunner:
    """
    Runs baseline evaluation on the existing HuggingFace deployment.
    
    This establishes performance benchmarks for:
    - Current embedding model (BGE)
    - Current retrieval strategy (semantic only)
    - Current chunking (token-based, 500 chunks)
    - Current LLM (Llama-3.3-70B)
    """
    
    def __init__(self, language: str = "english"):
        """
        Initialize baseline runner.
        
        Args:
            language: 'english' or 'sinhala'
        """
        self.language = language
        self.logger = logging.getLogger(f"BaselineRunner_{language}")
        self.metrics_calculator = EvaluationMetrics()
        
        # Load appropriate test dataset
        dataset_file = f"science_g11_{language}_qa.json"
        try:
            self.dataset = load_test_dataset(dataset_file)
            self.test_questions = get_questions(self.dataset)
            self.logger.info(f"Loaded {len(self.test_questions)} test questions")
        except FileNotFoundError:
            self.logger.warning(f"Test dataset not found: {dataset_file}")
            self.test_questions = []
        
        # Initialize RAG system
        self.baseline_wrapper = None
        
    def setup_baseline_system(self):
        """Set up the baseline RAG system"""
        try:
            self.baseline_wrapper = get_baseline_rag(language=self.language)
            if self.baseline_wrapper is None:
                self.logger.error("Could not initialize baseline RAG system")
                return False
            self.logger.info("Baseline system initialized")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize baseline system: {e}")
            return False
    
    def _validate_answer_quality(self, answer: str, question: Dict[str, Any]) -> bool:
        """
        Validate if answer is actually useful and not garbage.
        
        Args:
            answer: Generated answer text
            question: Question dictionary
            
        Returns:
            True if answer passes quality checks
        """
        if not answer or len(answer.strip()) < 20:
            self.logger.debug(f"Answer too short: {len(answer.strip())} chars")
            return False
        
        # Check for repetitive patterns (garbage LLM output)
        if self._check_repetition(answer):
            self.logger.debug("Answer is repetitive (garbage detected)")
            return False
        
        # Check if answer contains mostly the same word repeated
        words = answer.split()
        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:  # Less than 30% unique words
                self.logger.debug(f"Answer has low unique word ratio: {unique_ratio:.2f}")
                return False
        
        return True
    
    def _check_repetition(self, text: str) -> bool:
        """
        Check if text is repetitive (indicating garbage LLM output).
        
        Args:
            text: Text to check
            
        Returns:
            True if text is repetitive
        """
        words = text.split()
        if len(words) < 10:
            return False
        
        # Check for same phrase repeated multiple times
        chunk_size = min(10, len(words) // 3)
        chunks = []
        
        for i in range(0, len(words) - chunk_size + 1, chunk_size):
            chunk = ' '.join(words[i:i+chunk_size])
            chunks.append(chunk)
        
        if len(chunks) < 2:
            return False
        
        # Count identical chunks
        from collections import Counter
        chunk_counts = Counter(chunks)
        max_repetition = max(chunk_counts.values())
        
        # If same chunk appears more than twice, it's repetitive
        return max_repetition > 2
    
    def _check_retrieval_relevance(self, docs: List[Any], query: str) -> bool:
        """
        Check if retrieved documents seem relevant and not corrupted.
        
        Args:
            docs: List of retrieved documents
            query: Query text
            
        Returns:
            True if retrieval seems relevant
        """
        if not docs:
            self.logger.debug("No documents retrieved")
            return False
        
        # Check first few docs for quality
        corrupted_count = 0
        for doc in docs[:3]:
            content = doc.page_content
            
            # Check if content is too short
            if len(content.strip()) < 50:
                corrupted_count += 1
                continue
            
            # Check if content contains mostly non-alphabetic characters (encoding issues)
            alpha_count = sum(c.isalpha() or c.isspace() for c in content)
            alpha_ratio = alpha_count / max(len(content), 1)
            
            if alpha_ratio < 0.5:  # Less than 50% alphabetic + spaces
                corrupted_count += 1
                self.logger.debug(f"Doc has low alpha ratio: {alpha_ratio:.2f}")
        
        # If more than half are corrupted, retrieval is bad
        if corrupted_count > len(docs[:3]) / 2:
            self.logger.debug(f"Too many corrupted docs: {corrupted_count}/{len(docs[:3])}")
            return False
        
        return True
    
    def _calculate_answer_quality_score(self, answer: str) -> float:
        """
        Calculate a quality score for the answer (0-1).
        
        Args:
            answer: Generated answer text
            
        Returns:
            Quality score between 0 and 1
        """
        if not answer:
            return 0.0
        
        score = 0.0
        
        # Length score (reasonable length)
        length = len(answer.strip())
        if 50 < length < 2000:
            score += 0.3
        elif 20 < length <= 50 or 2000 <= length < 5000:
            score += 0.15
        
        # Diversity score (unique words)
        words = answer.split()
        if len(words) > 0:
            unique_ratio = len(set(words)) / len(words)
            score += unique_ratio * 0.4
        
        # Structure score (has punctuation/sentences)
        has_punctuation = any(c in answer for c in '.!?')
        if has_punctuation:
            score += 0.15
        
        # Coherence score (not too many special characters)
        alpha_count = sum(c.isalpha() or c.isspace() for c in answer)
        alpha_ratio = alpha_count / max(len(answer), 1)
        if alpha_ratio > 0.7:
            score += 0.15
        
        return min(score, 1.0)
    
    def _log_retrieved_docs(self, question_id: str, docs: List[Any]):
        """
        Log retrieved documents for debugging.
        
        Args:
            question_id: Question identifier
            docs: Retrieved documents
        """
        self.logger.debug(f"Retrieved {len(docs)} docs for {question_id}:")
        for i, doc in enumerate(docs[:3]):
            preview = doc.page_content[:100].replace('\n', ' ')
            page = doc.metadata.get("page", "?")
            self.logger.debug(f"  Doc {i+1} (page {page}): {preview}...")
    
    async def evaluate_single_query(self, question: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a single query through the baseline system.
        
        Args:
            question: Question dictionary from test dataset
            
        Returns:
            Result dictionary with answer, metrics, and metadata
        """
        query_text = question["question"]
        
        start_time = time.time()
        
        try:
            # Get retriever and LLM from wrapper
            retriever = self.baseline_wrapper.get_retriever()
            llm = self.baseline_wrapper.get_llm()
            
            # Retrieve documents
            retrieval_start = time.time()
            retrieved_docs = retriever.get_relevant_documents(query_text)
            retrieval_time = time.time() - retrieval_start
            
            # Log retrieved documents for debugging
            self._log_retrieved_docs(question["id"], retrieved_docs)
            
            # Validate retrieval quality
            retrieval_valid = self._check_retrieval_relevance(retrieved_docs, query_text)
            
            # Generate answer
            generation_start = time.time()
            answer = self.baseline_wrapper.predict(query_text, llm=llm, retriever=retriever)
            generation_time = time.time() - generation_start
            
            total_time = time.time() - start_time
            
            # Validate answer quality
            answer_valid = self._validate_answer_quality(answer, question)
            
            # Overall success depends on both retrieval and generation quality
            is_successful = answer_valid and retrieval_valid and len(retrieved_docs) > 0
            
            # Extract document metadata
            sources = []
            for doc in retrieved_docs[:5]:  # Top 5 documents
                sources.append({
                    "content": doc.page_content[:200],
                    "page": doc.metadata.get("page", "unknown"),
                    "source": doc.metadata.get("source", "unknown")
                })
            
            result = {
                "question_id": question["id"],
                "question": query_text,
                "answer": answer,
                "expected_answer": question.get("expected_answer", ""),
                "retrieved_docs_count": len(retrieved_docs),
                "sources": sources,
                "retrieval_time_ms": retrieval_time * 1000,
                "generation_time_ms": generation_time * 1000,
                "total_time_ms": total_time * 1000,
                "success": is_successful,
                "validation_flags": {
                    "answer_has_content": len(answer.strip()) > 20,
                    "answer_not_repetitive": not self._check_repetition(answer),
                    "retrieval_relevant": retrieval_valid,
                    "answer_quality_score": self._calculate_answer_quality_score(answer)
                }
            }
            
            status = "✓" if is_successful else "✗"
            self.logger.info(f"{status} Evaluated question {question['id']} in {total_time:.2f}s (success={is_successful})")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Failed to evaluate question {question['id']}: {e}")
            return {
                "question_id": question["id"],
                "question": query_text,
                "answer": "",
                "expected_answer": question.get("expected_answer", ""),
                "error": str(e),
                "success": False,
                "validation_flags": {
                    "error": True
                }
            }
    
    async def run_baseline_evaluation(self) -> Tuple[Dict[str, float], List[Dict[str, Any]], float]:
        """
        Run complete baseline evaluation.
        
        Returns:
            Tuple of (metrics_dict, query_results, estimated_cost)
        """
        self.logger.info(f"Starting baseline evaluation for {self.language}")
        
        if not self.setup_baseline_system():
            self.logger.error("Failed to set up baseline system")
            return {}, [], 0.0
        
        # Evaluate all test questions
        query_results = []
        
        for question in self.test_questions:
            result = await self.evaluate_single_query(question)
            query_results.append(result)
            
            # Small delay to avoid rate limiting
            await asyncio.sleep(0.5)
        
        # Calculate aggregate metrics
        metrics = self._calculate_metrics(query_results)
        
        # Estimate cost (rough approximation)
        estimated_cost = self._estimate_cost(query_results)
        
        self.logger.info(f"Baseline evaluation complete. Metrics: {metrics}")
        
        return metrics, query_results, estimated_cost
    
    def _calculate_metrics(self, query_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate aggregate metrics from query results"""
        
        successful_results = [r for r in query_results if r.get("success", False)]
        
        if not successful_results:
            return {}
        
        metrics = {}
        
        # Latency metrics
        retrieval_times = [r["retrieval_time_ms"] for r in successful_results]
        generation_times = [r["generation_time_ms"] for r in successful_results]
        total_times = [r["total_time_ms"] for r in successful_results]
        
        metrics["avg_retrieval_time_ms"] = sum(retrieval_times) / len(retrieval_times)
        metrics["avg_generation_time_ms"] = sum(generation_times) / len(generation_times)
        metrics["avg_total_time_ms"] = sum(total_times) / len(total_times)
        metrics["p95_total_time_ms"] = sorted(total_times)[int(len(total_times) * 0.95)]
        
        # Success rate
        metrics["success_rate"] = len(successful_results) / len(query_results)
        
        # Retrieval metrics (basic)
        retrieved_counts = [r["retrieved_docs_count"] for r in successful_results]
        metrics["avg_retrieved_docs"] = sum(retrieved_counts) / len(retrieved_counts)
        
        # Placeholder for generation quality metrics
        # These require proper evaluation against expected answers
        metrics["answer_length_avg"] = sum(len(r.get("answer", "")) for r in successful_results) / len(successful_results)
        
        # Note: Full metrics (BLEU, ROUGE, etc.) require implementation of proper scorers
        # Will be implemented in the metrics module
        
        return metrics
    
    def _estimate_cost(self, query_results: List[Dict[str, Any]]) -> float:
        """
        Estimate API cost based on token usage.
        
        Note: This is a rough estimate. Actual cost tracking requires
        monitoring API response headers.
        """
        # Rough estimation:
        # - Average question: ~50 tokens
        # - Average context: ~1000 tokens  
        # - Average answer: ~200 tokens
        # Total per query: ~1250 tokens
        
        successful_queries = len([r for r in query_results if r.get("success", False)])
        
        # Together.ai free tier is free, but estimate for paid models
        tokens_per_query = 1250
        total_tokens = successful_queries * tokens_per_query
        
        # Llama-3.3-70B pricing (approximate): $0.60 per 1M tokens
        cost_per_1m_tokens = 0.60
        estimated_cost = (total_tokens / 1_000_000) * cost_per_1m_tokens
        
        return estimated_cost
    
    def save_results(self, metrics: Dict[str, float], query_results: List[Dict[str, Any]]):
        """Save baseline results to JSON and CSV files"""
        results_dir = Path(__file__).parent / "results" / "baseline"
        results_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON (existing functionality)
        json_filename = f"baseline_{self.language}_{timestamp}.json"
        output_data = {
            "language": self.language,
            "timestamp": datetime.now().isoformat(),
            "config": {
                "embedding_model": "BAAI/bge-base-en-v1.5",  # Updated to match fix
                "retrieval_strategy": "semantic",
                "chunk_size": 500,
                "chunk_overlap": 0,
                "llm_model": "meta-llama/Llama-3.2-3B-Instruct-Turbo"  # Updated
            },
            "metrics": metrics,
            "query_results": query_results
        }
        
        json_filepath = results_dir / json_filename
        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Saved baseline results to {json_filepath}")
        
        # Save CSV for easy comparison
        csv_filename = f"baseline_{self.language}_{timestamp}.csv"
        csv_filepath = results_dir / csv_filename
        self._save_results_to_csv(csv_filepath, query_results, metrics)
        self.logger.info(f"Saved CSV results to {csv_filepath}")
    
    def _save_results_to_csv(self, filepath: Path, query_results: List[Dict[str, Any]], metrics: Dict[str, float]):
        """Save results to CSV format for easy viewing in Excel/Sheets"""
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'question_id',
                'question',
                'question_type',
                'generated_answer',
                'expected_answer',
                'success',
                'retrieval_time_ms',
                'generation_time_ms',
                'total_time_ms',
                'retrieved_docs_count',
                'answer_length',
                'error'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in query_results:
                # Extract question details - handle both dict and string formats
                question_data = result.get('question', {})
                
                # Handle case where question is stored as a string (query field)
                if isinstance(question_data, str):
                    question_text = question_data
                    question_type = 'N/A'
                    expected_answer = 'N/A'
                elif isinstance(question_data, dict):
                    question_text = question_data.get('question', result.get('query', 'N/A'))
                    question_type = question_data.get('question_type', 'N/A')
                    expected_answer = question_data.get('expected_answer', 'N/A')
                else:
                    question_text = result.get('query', 'N/A')
                    question_type = 'N/A'
                    expected_answer = 'N/A'
                
                row = {
                    'question_id': result.get('question_id', 'N/A'),
                    'question': question_text,
                    'question_type': question_type,
                    'generated_answer': result.get('answer', 'N/A'),
                    'expected_answer': expected_answer,
                    'success': result.get('success', False),
                    'retrieval_time_ms': f"{result.get('retrieval_time', 0) * 1000:.2f}",
                    'generation_time_ms': f"{result.get('generation_time', 0) * 1000:.2f}",
                    'total_time_ms': f"{result.get('total_time', 0) * 1000:.2f}",
                    'retrieved_docs_count': result.get('retrieved_docs_count', 0),
                    'answer_length': len(result.get('answer', '')),
                    'error': result.get('error', '')
                }
                
                writer.writerow(row)
            
            # Add summary row
            writer.writerow({})  # Empty row
            writer.writerow({'question_id': 'SUMMARY METRICS'})
            
            for metric_name, value in sorted(metrics.items()):
                writer.writerow({
                    'question_id': metric_name,
                    'question': f"{value:.4f}"
                })
    
    def create_baseline_report(self, metrics: Dict[str, float]) -> str:
        """Create a markdown report of baseline performance"""
        
        report_lines = [
            f"# Baseline Evaluation Report - {self.language.title()}",
            f"\n**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Test Questions:** {len(self.test_questions)}",
            "\n## System Configuration\n",
            "- **Embedding Model:** BAAI/bge-large-en-v1.5",
            "- **Retrieval Strategy:** Semantic (cosine similarity)",
            "- **Chunking:** Token-based, 500 tokens, 0 overlap",
            "- **LLM:** meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
            "- **Temperature:** 0.2",
            "\n## Performance Metrics\n",
        ]
        
        # Add metrics
        for metric_name, value in sorted(metrics.items()):
            report_lines.append(f"- **{metric_name}:** {value:.4f}")
        
        report_lines.extend([
            "\n## Next Steps\n",
            "This baseline will be compared against experimental configurations testing:",
            "- Different embedding models (BGE, E5, multilingual)",
            "- Different retrieval strategies (BM25, hybrid)",
            "- Different chunking strategies",
            "- Different LLM models",
            "- Translation vs native approaches"
        ])
        
        return "\n".join(report_lines)


async def main():
    """Main entry point for baseline evaluation"""
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 60)
    print("BASELINE EVALUATION - Current HuggingFace Deployment")
    print("=" * 60)
    
    # Run English baseline
    print("\n📊 Evaluating English system...")
    english_runner = BaselineRunner(language="english")
    en_metrics, en_results, en_cost = await english_runner.run_baseline_evaluation()
    english_runner.save_results(en_metrics, en_results)
    
    print("\n✅ English Baseline Results:")
    for key, value in en_metrics.items():
        print(f"   {key}: {value:.4f}")
    print(f"   Estimated cost: ${en_cost:.4f}")
    
    # Generate report
    en_report = english_runner.create_baseline_report(en_metrics)
    report_path = Path(__file__).parent / "results" / "baseline" / "baseline_english_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, 'w') as f:
        f.write(en_report)
    print(f"\n📄 Report saved to: {report_path}")
    
    # Run Sinhala baseline
    print("\n📊 Evaluating Sinhala system...")
    sinhala_runner = BaselineRunner(language="sinhala")
    si_metrics, si_results, si_cost = await sinhala_runner.run_baseline_evaluation()
    sinhala_runner.save_results(si_metrics, si_results)
    
    print("\n✅ Sinhala Baseline Results:")
    for key, value in si_metrics.items():
        print(f"   {key}: {value:.4f}")
    print(f"   Estimated cost: ${si_cost:.4f}")
    
    # Generate report
    si_report = sinhala_runner.create_baseline_report(si_metrics)
    report_path = Path(__file__).parent / "results" / "baseline" / "baseline_sinhala_report.md"
    with open(report_path, 'w') as f:
        f.write(si_report)
    print(f"📄 Report saved to: {report_path}")
    
    print("\n" + "=" * 60)
    print("✅ BASELINE EVALUATION COMPLETE")
    print("=" * 60)
    print("\nBaseline metrics established. These will serve as the comparison")
    print("benchmark for all experimental configurations.")


if __name__ == "__main__":
    asyncio.run(main())


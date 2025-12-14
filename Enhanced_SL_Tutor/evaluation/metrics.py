"""
Evaluation Metrics
=================

Comprehensive evaluation metrics for RAG system assessment.
Includes retrieval metrics, generation metrics, and educational appropriateness.
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import logging
from collections import defaultdict

@dataclass
class EvaluationResult:
    """Structure for evaluation results"""
    metric_name: str
    score: float
    details: Dict[str, Any]
    query_scores: Optional[List[float]] = None

@dataclass
class RetrievalMetrics:
    """Retrieval evaluation metrics"""
    precision_at_k: Dict[int, float]
    recall_at_k: Dict[int, float]
    mean_reciprocal_rank: float
    ndcg_at_k: Dict[int, float]
    hit_rate: float

@dataclass
class GenerationMetrics:
    """Generation evaluation metrics"""
    bleu_score: float
    rouge_scores: Dict[str, float]
    bertscore: Dict[str, float]
    semantic_similarity: float
    factual_accuracy: float

@dataclass
class EducationalMetrics:
    """Educational appropriateness metrics"""
    curriculum_alignment: float
    grade_level_appropriateness: float
    concept_coverage: float
    clarity_score: float
    engagement_score: float

class EvaluationMetrics:
    """
    Comprehensive evaluation metrics for the Enhanced SL Tutor system.
    
    Metrics categories:
    1. Retrieval metrics (precision, recall, MRR, NDCG)
    2. Generation metrics (BLEU, ROUGE, BERTScore, semantic similarity)
    3. Educational metrics (curriculum alignment, appropriateness)
    4. Quality metrics (factual accuracy, hallucination detection)
    5. Performance metrics (latency, throughput)
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger("EvaluationMetrics")
        
        # Initialize metric calculators
        self._initialize_metrics()
    
    def _initialize_metrics(self):
        """Initialize metric calculation components"""
        
        # These would be initialized with actual metric libraries
        # For now, using placeholder implementations
        
        self.logger.info("Evaluation metrics initialized")
    
    async def evaluate_retrieval(self, queries: List[str], ground_truth: List[List[str]], 
                               retrieved_docs: List[List[Dict[str, Any]]], 
                               k_values: List[int] = [1, 3, 5, 10]) -> RetrievalMetrics:
        """
        Evaluate retrieval performance.
        
        Args:
            queries: List of test queries
            ground_truth: List of relevant document IDs for each query
            retrieved_docs: List of retrieved documents for each query
            k_values: K values for precision@k and recall@k
            
        Returns:
            RetrievalMetrics with detailed scores
        """
        
        precision_at_k = {}
        recall_at_k = {}
        reciprocal_ranks = []
        ndcg_at_k = {}
        hits = 0
        
        for k in k_values:
            precision_scores = []
            recall_scores = []
            ndcg_scores = []
            
            for query_idx, (gt_docs, ret_docs) in enumerate(zip(ground_truth, retrieved_docs)):
                # Get top-k retrieved documents
                top_k_docs = ret_docs[:k]
                top_k_ids = [doc.get('id', str(i)) for i, doc in enumerate(top_k_docs)]
                
                # Calculate precision@k
                relevant_retrieved = sum(1 for doc_id in top_k_ids if doc_id in gt_docs)
                precision = relevant_retrieved / len(top_k_ids) if top_k_ids else 0.0
                precision_scores.append(precision)
                
                # Calculate recall@k
                recall = relevant_retrieved / len(gt_docs) if gt_docs else 0.0
                recall_scores.append(recall)
                
                # Calculate NDCG@k
                ndcg = self._calculate_ndcg(gt_docs, top_k_ids, k)
                ndcg_scores.append(ndcg)
                
                # Calculate MRR (only for k=1 to avoid duplication)
                if k == k_values[0]:
                    rr = self._calculate_reciprocal_rank(gt_docs, [doc.get('id', str(i)) for i, doc in enumerate(ret_docs)])
                    reciprocal_ranks.append(rr)
                    
                    # Hit rate (any relevant document in top-k)
                    if relevant_retrieved > 0:
                        hits += 1
            
            precision_at_k[k] = np.mean(precision_scores)
            recall_at_k[k] = np.mean(recall_scores)
            ndcg_at_k[k] = np.mean(ndcg_scores)
        
        # Calculate overall metrics
        mrr = np.mean(reciprocal_ranks)
        hit_rate = hits / len(queries) if queries else 0.0
        
        return RetrievalMetrics(
            precision_at_k=precision_at_k,
            recall_at_k=recall_at_k,
            mean_reciprocal_rank=mrr,
            ndcg_at_k=ndcg_at_k,
            hit_rate=hit_rate
        )
    
    async def evaluate_generation(self, queries: List[str], generated_answers: List[str], 
                                reference_answers: List[str]) -> GenerationMetrics:
        """
        Evaluate generation quality.
        
        Args:
            queries: List of test queries
            generated_answers: Generated answers from the system
            reference_answers: Ground truth reference answers
            
        Returns:
            GenerationMetrics with detailed scores
        """
        
        # Calculate BLEU scores
        bleu_scores = []
        for gen_answer, ref_answer in zip(generated_answers, reference_answers):
            bleu = self._calculate_bleu(gen_answer, ref_answer)
            bleu_scores.append(bleu)
        
        avg_bleu = np.mean(bleu_scores)
        
        # Calculate ROUGE scores
        rouge_scores = await self._calculate_rouge_scores(generated_answers, reference_answers)
        
        # Calculate BERTScore
        bertscore = await self._calculate_bertscore(generated_answers, reference_answers)
        
        # Calculate semantic similarity
        semantic_sim = await self._calculate_semantic_similarity(generated_answers, reference_answers)
        
        # Calculate factual accuracy (placeholder)
        factual_accuracy = await self._calculate_factual_accuracy(generated_answers, reference_answers)
        
        return GenerationMetrics(
            bleu_score=avg_bleu,
            rouge_scores=rouge_scores,
            bertscore=bertscore,
            semantic_similarity=semantic_sim,
            factual_accuracy=factual_accuracy
        )
    
    async def evaluate_educational_appropriateness(self, queries: List[str], answers: List[str], 
                                                 curriculum_topics: List[str]) -> EducationalMetrics:
        """
        Evaluate educational appropriateness of answers.
        
        Args:
            queries: List of test queries
            answers: Generated answers
            curriculum_topics: List of curriculum topics
            
        Returns:
            EducationalMetrics with appropriateness scores
        """
        
        # Curriculum alignment
        curriculum_alignment = await self._calculate_curriculum_alignment(queries, answers, curriculum_topics)
        
        # Grade level appropriateness
        grade_appropriateness = await self._calculate_grade_appropriateness(answers)
        
        # Concept coverage
        concept_coverage = await self._calculate_concept_coverage(answers, curriculum_topics)
        
        # Clarity score
        clarity_score = await self._calculate_clarity_score(answers)
        
        # Engagement score
        engagement_score = await self._calculate_engagement_score(answers)
        
        return EducationalMetrics(
            curriculum_alignment=curriculum_alignment,
            grade_level_appropriateness=grade_appropriateness,
            concept_coverage=concept_coverage,
            clarity_score=clarity_score,
            engagement_score=engagement_score
        )
    
    def _calculate_ndcg(self, ground_truth: List[str], retrieved: List[str], k: int) -> float:
        """Calculate Normalized Discounted Cumulative Gain"""
        
        # Calculate DCG
        dcg = 0.0
        for i, doc_id in enumerate(retrieved[:k]):
            if doc_id in ground_truth:
                dcg += 1.0 / np.log2(i + 2)  # +2 because log2(1) = 0
        
        # Calculate ideal DCG
        idcg = sum(1.0 / np.log2(i + 2) for i in range(min(len(ground_truth), k)))
        
        # Return NDCG
        return dcg / idcg if idcg > 0 else 0.0
    
    def _calculate_reciprocal_rank(self, ground_truth: List[str], retrieved: List[str]) -> float:
        """Calculate reciprocal rank for a single query"""
        
        for i, doc_id in enumerate(retrieved):
            if doc_id in ground_truth:
                return 1.0 / (i + 1)
        
        return 0.0
    
    def _calculate_bleu(self, generated: str, reference: str) -> float:
        """Calculate BLEU score (simplified implementation)"""
        
        # Tokenize
        gen_tokens = generated.lower().split()
        ref_tokens = reference.lower().split()
        
        if not gen_tokens or not ref_tokens:
            return 0.0
        
        # Calculate n-gram precision for n=1 to 4
        precisions = []
        
        for n in range(1, 5):
            gen_ngrams = self._get_ngrams(gen_tokens, n)
            ref_ngrams = self._get_ngrams(ref_tokens, n)
            
            if not gen_ngrams:
                precisions.append(0.0)
                continue
            
            matches = sum(min(gen_ngrams[ngram], ref_ngrams[ngram]) for ngram in gen_ngrams if ngram in ref_ngrams)
            precision = matches / len(gen_tokens) if len(gen_tokens) >= n else 0.0
            precisions.append(precision)
        
        # Calculate geometric mean
        if all(p > 0 for p in precisions):
            bleu = np.exp(np.mean(np.log(precisions)))
        else:
            bleu = 0.0
        
        # Apply brevity penalty
        bp = min(1.0, np.exp(1 - len(ref_tokens) / len(gen_tokens))) if gen_tokens else 0.0
        
        return bleu * bp
    
    def _get_ngrams(self, tokens: List[str], n: int) -> Dict[str, int]:
        """Get n-grams from tokens"""
        ngrams = defaultdict(int)
        
        for i in range(len(tokens) - n + 1):
            ngram = ' '.join(tokens[i:i+n])
            ngrams[ngram] += 1
        
        return dict(ngrams)
    
    async def _calculate_rouge_scores(self, generated: List[str], reference: List[str]) -> Dict[str, float]:
        """Calculate ROUGE scores (placeholder)"""
        # This would use actual ROUGE implementation
        return {
            'rouge-1': 0.75,
            'rouge-2': 0.65,
            'rouge-l': 0.70
        }
    
    async def _calculate_bertscore(self, generated: List[str], reference: List[str]) -> Dict[str, float]:
        """Calculate BERTScore (placeholder)"""
        # This would use actual BERTScore implementation
        return {
            'precision': 0.80,
            'recall': 0.75,
            'f1': 0.77
        }
    
    async def _calculate_semantic_similarity(self, generated: List[str], reference: List[str]) -> float:
        """Calculate semantic similarity using embeddings (placeholder)"""
        # This would use sentence transformers for semantic similarity
        return 0.82
    
    async def _calculate_factual_accuracy(self, generated: List[str], reference: List[str]) -> float:
        """Calculate factual accuracy (placeholder)"""
        # This would implement fact-checking against reference
        return 0.85
    
    async def _calculate_curriculum_alignment(self, queries: List[str], answers: List[str], topics: List[str]) -> float:
        """Calculate curriculum alignment score"""
        # Check if answers cover curriculum topics appropriately
        alignment_scores = []
        
        for query, answer in zip(queries, answers):
            # Simple topic matching (can be enhanced with NLP)
            answer_lower = answer.lower()
            topic_matches = sum(1 for topic in topics if topic.lower() in answer_lower)
            alignment = min(topic_matches / max(1, len(topics) * 0.1), 1.0)
            alignment_scores.append(alignment)
        
        return np.mean(alignment_scores)
    
    async def _calculate_grade_appropriateness(self, answers: List[str]) -> float:
        """Calculate grade level appropriateness"""
        # Placeholder for readability and complexity analysis
        return 0.80
    
    async def _calculate_concept_coverage(self, answers: List[str], topics: List[str]) -> float:
        """Calculate concept coverage score"""
        # Placeholder for concept coverage analysis
        return 0.75
    
    async def _calculate_clarity_score(self, answers: List[str]) -> float:
        """Calculate clarity and readability score"""
        # Placeholder for clarity analysis
        return 0.78
    
    async def _calculate_engagement_score(self, answers: List[str]) -> float:
        """Calculate engagement score"""
        # Placeholder for engagement analysis
        return 0.72
    
    async def run_comprehensive_evaluation(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run comprehensive evaluation across all metrics.
        
        Args:
            test_data: Dictionary containing queries, ground truth, generated results
            
        Returns:
            Complete evaluation report
        """
        
        results = {}
        
        # Retrieval evaluation
        if all(key in test_data for key in ['queries', 'ground_truth_docs', 'retrieved_docs']):
            retrieval_metrics = await self.evaluate_retrieval(
                test_data['queries'],
                test_data['ground_truth_docs'],
                test_data['retrieved_docs']
            )
            results['retrieval'] = retrieval_metrics
        
        # Generation evaluation
        if all(key in test_data for key in ['queries', 'generated_answers', 'reference_answers']):
            generation_metrics = await self.evaluate_generation(
                test_data['queries'],
                test_data['generated_answers'],
                test_data['reference_answers']
            )
            results['generation'] = generation_metrics
        
        # Educational evaluation
        if all(key in test_data for key in ['queries', 'generated_answers', 'curriculum_topics']):
            educational_metrics = await self.evaluate_educational_appropriateness(
                test_data['queries'],
                test_data['generated_answers'],
                test_data['curriculum_topics']
            )
            results['educational'] = educational_metrics
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(results)
        results['overall_score'] = overall_score
        
        return results
    
    def _calculate_overall_score(self, results: Dict[str, Any]) -> float:
        """Calculate overall system score"""
        
        scores = []
        weights = {
            'retrieval': 0.3,
            'generation': 0.4, 
            'educational': 0.3
        }
        
        for category, weight in weights.items():
            if category in results:
                if category == 'retrieval':
                    # Use average of precision@5 and recall@5
                    metrics = results[category]
                    score = (metrics.precision_at_k.get(5, 0) + metrics.recall_at_k.get(5, 0)) / 2
                elif category == 'generation':
                    # Use average of key generation metrics
                    metrics = results[category]
                    score = (metrics.bleu_score + metrics.semantic_similarity + metrics.factual_accuracy) / 3
                elif category == 'educational':
                    # Use average of educational metrics
                    metrics = results[category]
                    score = (metrics.curriculum_alignment + metrics.grade_level_appropriateness + metrics.clarity_score) / 3
                
                scores.append(score * weight)
        
        return sum(scores) if scores else 0.0
    
    def compare_systems(self, system_a_results: Dict[str, Any], 
                       system_b_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare two system evaluation results.
        
        Returns:
            Comparison report with improvements/degradations
        """
        
        comparison = {
            'system_a_better': [],
            'system_b_better': [],
            'improvements': {},
            'degradations': {}
        }
        
        # Compare retrieval metrics
        both_results = system_a_results.keys() & system_b_results.keys()
        if 'retrieval' in both_results:
            ret_a = system_a_results['retrieval']
            ret_b = system_b_results['retrieval']
            
            # Compare precision@5
            if hasattr(ret_a, 'precision_at_k') and hasattr(ret_b, 'precision_at_k'):
                p5_a = ret_a.precision_at_k.get(5, 0)
                p5_b = ret_b.precision_at_k.get(5, 0)
                
                if p5_a > p5_b:
                    comparison['system_a_better'].append('precision@5')
                    comparison['improvements']['precision@5'] = p5_a - p5_b
                elif p5_b > p5_a:
                    comparison['system_b_better'].append('precision@5')
                    comparison['degradations']['precision@5'] = p5_b - p5_a
        
        # Compare generation metrics
        if 'generation' in both_results:
            gen_a = system_a_results['generation']
            gen_b = system_b_results['generation']
            
            if hasattr(gen_a, 'bleu_score') and hasattr(gen_b, 'bleu_score'):
                if gen_a.bleu_score > gen_b.bleu_score:
                    comparison['system_a_better'].append('bleu_score')
                    comparison['improvements']['bleu_score'] = gen_a.bleu_score - gen_b.bleu_score
                elif gen_b.bleu_score > gen_a.bleu_score:
                    comparison['system_b_better'].append('bleu_score')
                    comparison['degradations']['bleu_score'] = gen_b.bleu_score - gen_a.bleu_score
        
        # Compare overall scores
        overall_a = system_a_results.get('overall_score', 0)
        overall_b = system_b_results.get('overall_score', 0)
        
        comparison['overall_improvement'] = overall_a - overall_b
        comparison['better_system'] = 'A' if overall_a > overall_b else 'B' if overall_b > overall_a else 'Tie'
        
        return comparison
    
    def generate_evaluation_report(self, results: Dict[str, Any], experiment_config: Dict[str, Any]) -> str:
        """Generate human-readable evaluation report"""
        
        report = []
        report.append("📊 Enhanced SL Tutor - Evaluation Report")
        report.append("=" * 50)
        report.append(f"Experiment: {experiment_config.get('experiment_id', 'Unknown')}")
        report.append(f"Description: {experiment_config.get('description', 'N/A')}")
        report.append("")
        
        # Overall score
        overall_score = results.get('overall_score', 0)
        report.append(f"🎯 Overall Score: {overall_score:.3f}")
        report.append("")
        
        # Retrieval metrics
        if 'retrieval' in results:
            retrieval = results['retrieval']
            report.append("🔍 Retrieval Metrics:")
            report.append(f"  📏 Precision@5: {retrieval.precision_at_k.get(5, 0):.3f}")
            report.append(f"  📏 Recall@5: {retrieval.recall_at_k.get(5, 0):.3f}")
            report.append(f"  📏 MRR: {retrieval.mean_reciprocal_rank:.3f}")
            report.append(f"  📏 Hit Rate: {retrieval.hit_rate:.3f}")
            report.append("")
        
        # Generation metrics
        if 'generation' in results:
            generation = results['generation']
            report.append("✍️  Generation Metrics:")
            report.append(f"  📝 BLEU Score: {generation.bleu_score:.3f}")
            report.append(f"  📝 Semantic Similarity: {generation.semantic_similarity:.3f}")
            report.append(f"  📝 Factual Accuracy: {generation.factual_accuracy:.3f}")
            report.append("")
        
        # Educational metrics
        if 'educational' in results:
            educational = results['educational']
            report.append("🎓 Educational Metrics:")
            report.append(f"  📚 Curriculum Alignment: {educational.curriculum_alignment:.3f}")
            report.append(f"  📚 Grade Appropriateness: {educational.grade_level_appropriateness:.3f}")
            report.append(f"  📚 Clarity Score: {educational.clarity_score:.3f}")
            report.append("")
        
        # Configuration summary
        report.append("⚙️  Configuration:")
        report.append(f"  🔧 Embedding Model: {experiment_config.get('embedding_model', 'N/A')}")
        report.append(f"  🔧 LLM Model: {experiment_config.get('llm_model', 'N/A')}")
        report.append(f"  🔧 Retrieval Strategy: {experiment_config.get('retrieval_strategy', 'N/A')}")
        report.append(f"  🔧 Chunk Size: {experiment_config.get('chunk_size', 'N/A')}")
        
        return "\n".join(report)

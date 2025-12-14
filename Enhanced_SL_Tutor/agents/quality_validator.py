"""
Quality Validator Agent
=======================

Validates answer quality, relevance, and educational appropriateness.
Performs fact-checking, hallucination detection, and content filtering.
"""

import asyncio
import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from .base_agent import BaseAgent, AgentResult
from .query_processor import QueryAnalysis
from .document_retriever import RetrievalResult
from .answer_synthesizer import SynthesizedAnswer

@dataclass
class ValidationResult:
    """Structure for validation results"""
    is_valid: bool
    quality_score: float
    validation_checks: Dict[str, bool]
    issues_found: List[str]
    recommendations: List[str]
    confidence_adjustment: float

@dataclass
class QualityMetrics:
    """Quality assessment metrics"""
    factual_accuracy: float
    relevance_score: float
    educational_appropriateness: float
    language_quality: float
    completeness: float
    source_alignment: float

class QualityValidatorAgent(BaseAgent):
    """
    Agent responsible for validating answer quality and educational appropriateness.
    
    Validation checks:
    - Factual accuracy against source documents
    - Relevance to the original query
    - Educational appropriateness for Grade 11 level
    - Language quality and clarity
    - Completeness of the answer
    - Hallucination detection
    - Content safety and appropriateness
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("QualityValidator", config)
        
        self.quality_threshold = config.get('quality_threshold', 0.7)
        self.enable_hallucination_detection = config.get('enable_hallucination_detection', True)
        self.educational_level = config.get('educational_level', 'grade_11')
        
        # Initialize validation components
        self._initialize_validators()
    
    def _initialize_validators(self):
        """Initialize validation components and models"""
        # Placeholder for initializing:
        # - Fact checking models
        # - Hallucination detection models  
        # - Educational content classifiers
        # - Language quality assessors
        
        self.forbidden_topics = [
            'inappropriate content',
            'harmful instructions',
            'personal information'
        ]
        
        self.grade_11_vocabulary = {
            'basic': ['cell', 'atom', 'energy', 'force', 'matter'],
            'intermediate': ['molecule', 'compound', 'acceleration', 'photosynthesis'],
            'advanced': ['mitochondria', 'electromagnetic', 'stoichiometry']
        }
        
        self.logger.info("Quality validation components initialized")
    
    async def process(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> AgentResult:
        """
        Main processing method for quality validation.
        
        Args:
            input_data: Dictionary containing QueryAnalysis, RetrievalResult, and SynthesizedAnswer
            context: Additional validation context
            
        Returns:
            AgentResult containing ValidationResult
        """
        start_time = self._start_execution("quality_validation")
        
        try:
            query_analysis = input_data.get('query_analysis')
            retrieval_result = input_data.get('retrieval_result') 
            synthesized_answer = input_data.get('synthesized_answer')
            
            if not all([query_analysis, retrieval_result, synthesized_answer]):
                raise ValueError("Missing required input components for validation")
            
            # Perform comprehensive quality validation
            validation_result = await self._validate_answer(
                query_analysis, retrieval_result, synthesized_answer, context or {}
            )
            
            execution_time = self._end_execution(start_time, "quality_validation", True)
            
            return AgentResult(
                success=True,
                data=validation_result,
                metadata={
                    'agent': self.name,
                    'validation_passed': validation_result.is_valid,
                    'quality_score': validation_result.quality_score,
                    'checks_performed': len(validation_result.validation_checks)
                },
                execution_time=execution_time,
                confidence_score=validation_result.quality_score
            )
            
        except Exception as e:
            execution_time = self._end_execution(start_time, "quality_validation", False)
            self.logger.error(f"Quality validation failed: {e}")
            
            return AgentResult(
                success=False,
                data=None,
                metadata={'agent': self.name},
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _validate_answer(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult, 
                             synthesized_answer: SynthesizedAnswer, context: Dict[str, Any]) -> ValidationResult:
        """Perform comprehensive answer validation"""
        
        validation_checks = {}
        issues_found = []
        recommendations = []
        
        # Run all validation checks
        quality_metrics = await self._assess_quality_metrics(query_analysis, retrieval_result, synthesized_answer)
        
        # Factual accuracy check
        validation_checks['factual_accuracy'] = await self._check_factual_accuracy(synthesized_answer, retrieval_result)
        
        # Relevance check
        validation_checks['relevance'] = await self._check_relevance(query_analysis, synthesized_answer)
        
        # Educational appropriateness check
        validation_checks['educational_appropriateness'] = await self._check_educational_appropriateness(synthesized_answer)
        
        # Language quality check
        validation_checks['language_quality'] = await self._check_language_quality(synthesized_answer)
        
        # Completeness check
        validation_checks['completeness'] = await self._check_completeness(query_analysis, synthesized_answer)
        
        # Hallucination detection
        if self.enable_hallucination_detection:
            validation_checks['hallucination_free'] = await self._detect_hallucinations(synthesized_answer, retrieval_result)
        
        # Content safety check
        validation_checks['content_safe'] = await self._check_content_safety(synthesized_answer)
        
        # Calculate overall quality score
        quality_score = self._calculate_overall_quality(quality_metrics, validation_checks)
        
        # Determine if answer passes validation
        is_valid = quality_score >= self.quality_threshold and all(
            validation_checks.get(check, False) for check in ['factual_accuracy', 'relevance', 'content_safe']
        )
        
        # Generate issues and recommendations
        issues_found, recommendations = self._generate_feedback(validation_checks, quality_metrics)
        
        # Calculate confidence adjustment
        confidence_adjustment = self._calculate_confidence_adjustment(quality_score, validation_checks)
        
        return ValidationResult(
            is_valid=is_valid,
            quality_score=quality_score,
            validation_checks=validation_checks,
            issues_found=issues_found,
            recommendations=recommendations,
            confidence_adjustment=confidence_adjustment
        )
    
    async def _assess_quality_metrics(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult,
                                    synthesized_answer: SynthesizedAnswer) -> QualityMetrics:
        """Assess detailed quality metrics"""
        
        # Factual accuracy (based on source alignment)
        factual_accuracy = await self._calculate_factual_accuracy(synthesized_answer, retrieval_result)
        
        # Relevance score (based on query-answer alignment)
        relevance_score = await self._calculate_relevance_score(query_analysis, synthesized_answer)
        
        # Educational appropriateness
        educational_appropriateness = await self._calculate_educational_appropriateness(synthesized_answer)
        
        # Language quality
        language_quality = await self._calculate_language_quality(synthesized_answer)
        
        # Completeness
        completeness = await self._calculate_completeness(query_analysis, synthesized_answer)
        
        # Source alignment
        source_alignment = await self._calculate_source_alignment(synthesized_answer, retrieval_result)
        
        return QualityMetrics(
            factual_accuracy=factual_accuracy,
            relevance_score=relevance_score,
            educational_appropriateness=educational_appropriateness,
            language_quality=language_quality,
            completeness=completeness,
            source_alignment=source_alignment
        )
    
    async def _check_factual_accuracy(self, synthesized_answer: SynthesizedAnswer, retrieval_result: RetrievalResult) -> bool:
        """Check if answer facts align with source documents"""
        answer_text = synthesized_answer.answer.lower()
        source_contents = [chunk.get('content', '').lower() for chunk in retrieval_result.chunks]
        
        # Simple fact checking by verifying key claims are supported by sources
        # This is a simplified version - could be enhanced with NLI models
        
        # Extract key statements from answer (simplified)
        statements = self._extract_key_statements(answer_text)
        
        supported_count = 0
        for statement in statements:
            if any(self._statement_supported_by_source(statement, source) for source in source_contents):
                supported_count += 1
        
        # Consider factually accurate if most statements are supported
        accuracy_ratio = supported_count / len(statements) if statements else 1.0
        return accuracy_ratio >= 0.8
    
    async def _check_relevance(self, query_analysis: QueryAnalysis, synthesized_answer: SynthesizedAnswer) -> bool:
        """Check if answer is relevant to the query"""
        answer_text = synthesized_answer.answer.lower()
        
        # Check if query entities are addressed in answer
        entity_coverage = sum(1 for entity in query_analysis.entities if entity.lower() in answer_text)
        entity_relevance = entity_coverage / len(query_analysis.entities) if query_analysis.entities else 1.0
        
        # Check if query keywords are present
        keyword_coverage = sum(1 for keyword in query_analysis.keywords if keyword in answer_text)
        keyword_relevance = keyword_coverage / len(query_analysis.keywords) if query_analysis.keywords else 1.0
        
        # Combined relevance score
        relevance_score = (entity_relevance * 0.6) + (keyword_relevance * 0.4)
        return relevance_score >= 0.6
    
    async def _check_educational_appropriateness(self, synthesized_answer: SynthesizedAnswer) -> bool:
        """Check if answer is appropriate for Grade 11 level"""
        answer_text = synthesized_answer.answer
        
        # Check vocabulary level
        words = re.findall(r'\b\w+\b', answer_text.lower())
        
        # Count vocabulary levels
        basic_count = sum(1 for word in words if word in self.grade_11_vocabulary['basic'])
        intermediate_count = sum(1 for word in words if word in self.grade_11_vocabulary['intermediate'])
        advanced_count = sum(1 for word in words if word in self.grade_11_vocabulary['advanced'])
        
        # Check if vocabulary distribution is appropriate
        total_grade_words = basic_count + intermediate_count + advanced_count
        if total_grade_words > 0:
            advanced_ratio = advanced_count / total_grade_words
            # Ensure not too many advanced terms for Grade 11
            return advanced_ratio <= 0.3
        
        return True  # Default to appropriate if no specific vocabulary found
    
    async def _check_language_quality(self, synthesized_answer: SynthesizedAnswer) -> bool:
        """Check language quality and clarity"""
        answer_text = synthesized_answer.answer
        
        # Basic language quality checks
        checks = {
            'has_content': len(answer_text.strip()) > 10,
            'proper_sentences': self._has_proper_sentences(answer_text),
            'reasonable_length': 50 <= len(answer_text.split()) <= 500,
            'no_repetition': not self._has_excessive_repetition(answer_text)
        }
        
        return sum(checks.values()) >= 3  # Pass if most checks succeed
    
    async def _check_completeness(self, query_analysis: QueryAnalysis, synthesized_answer: SynthesizedAnswer) -> bool:
        """Check if answer completely addresses the query"""
        # Based on query intent, check if answer format is appropriate
        intent = query_analysis.intent
        answer = synthesized_answer.answer
        
        completeness_checks = {
            'definition': 'definition' in answer.lower() or 'is a' in answer.lower() or 'refers to' in answer.lower(),
            'explanation': len(answer.split()) >= 50,  # Explanations should be substantial
            'comparison': any(word in answer.lower() for word in ['difference', 'similar', 'contrast', 'compare']),
            'calculation': any(word in answer.lower() for word in ['calculate', 'formula', 'equation', 'result']),
            'general': len(answer.split()) >= 20  # General answers should be reasonably detailed
        }
        
        return completeness_checks.get(intent, completeness_checks['general'])
    
    async def _detect_hallucinations(self, synthesized_answer: SynthesizedAnswer, retrieval_result: RetrievalResult) -> bool:
        """Detect potential hallucinations in the answer"""
        answer_text = synthesized_answer.answer.lower()
        source_contents = ' '.join([chunk.get('content', '') for chunk in retrieval_result.chunks]).lower()
        
        # Extract specific claims (numbers, dates, names) from answer
        specific_claims = self._extract_specific_claims(answer_text)
        
        # Check if specific claims are supported by sources
        supported_claims = 0
        for claim in specific_claims:
            if claim in source_contents:
                supported_claims += 1
        
        # Consider hallucination-free if most specific claims are supported
        if specific_claims:
            support_ratio = supported_claims / len(specific_claims)
            return support_ratio >= 0.7
        
        return True  # No specific claims to verify
    
    async def _check_content_safety(self, synthesized_answer: SynthesizedAnswer) -> bool:
        """Check for content safety and appropriateness"""
        answer_text = synthesized_answer.answer.lower()
        
        # Check for forbidden topics
        for topic in self.forbidden_topics:
            if topic in answer_text:
                return False
        
        return True
    
    def _calculate_overall_quality(self, metrics: QualityMetrics, validation_checks: Dict[str, bool]) -> float:
        """Calculate overall quality score"""
        # Weight different metrics
        metric_weights = {
            'factual_accuracy': 0.3,
            'relevance_score': 0.25,
            'educational_appropriateness': 0.15,
            'language_quality': 0.15,
            'completeness': 0.1,
            'source_alignment': 0.05
        }
        
        quality_score = sum(
            getattr(metrics, metric) * weight 
            for metric, weight in metric_weights.items()
        )
        
        # Apply penalties for failed critical checks
        critical_checks = ['factual_accuracy', 'relevance', 'content_safe']
        penalty = sum(0.1 for check in critical_checks if not validation_checks.get(check, False))
        
        return max(0.0, min(1.0, quality_score - penalty))
    
    def _generate_feedback(self, validation_checks: Dict[str, bool], metrics: QualityMetrics) -> Tuple[List[str], List[str]]:
        """Generate issues and recommendations based on validation results"""
        issues = []
        recommendations = []
        
        # Check each validation result and provide feedback
        if not validation_checks.get('factual_accuracy', False):
            issues.append("Answer contains claims not supported by source documents")
            recommendations.append("Ensure all factual claims are grounded in provided sources")
        
        if not validation_checks.get('relevance', False):
            issues.append("Answer does not fully address the query")
            recommendations.append("Include more specific information related to the question")
        
        if metrics.language_quality < 0.7:
            issues.append("Language quality could be improved")
            recommendations.append("Use clearer, more structured language appropriate for students")
        
        if metrics.completeness < 0.6:
            issues.append("Answer appears incomplete")
            recommendations.append("Provide more comprehensive coverage of the topic")
        
        return issues, recommendations
    
    def _calculate_confidence_adjustment(self, quality_score: float, validation_checks: Dict[str, bool]) -> float:
        """Calculate adjustment to confidence score based on validation"""
        if quality_score >= 0.9 and all(validation_checks.values()):
            return 0.1  # Boost confidence for high-quality answers
        elif quality_score < 0.5 or not validation_checks.get('factual_accuracy', False):
            return -0.2  # Reduce confidence for low-quality answers
        else:
            return 0.0  # No adjustment
    
    # Helper methods for validation checks
    def _extract_key_statements(self, text: str) -> List[str]:
        """Extract key factual statements from text"""
        # Simplified - split by sentences and filter for factual statements
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]
    
    def _statement_supported_by_source(self, statement: str, source: str) -> bool:
        """Check if a statement is supported by source content"""
        # Simplified support check - could be enhanced with semantic similarity
        key_words = re.findall(r'\b\w+\b', statement)
        support_count = sum(1 for word in key_words if word in source)
        return support_count >= len(key_words) * 0.7
    
    def _has_proper_sentences(self, text: str) -> bool:
        """Check if text has proper sentence structure"""
        sentences = re.split(r'[.!?]+', text)
        proper_sentences = sum(1 for s in sentences if len(s.strip()) > 5 and ' ' in s)
        return proper_sentences >= len(sentences) * 0.8
    
    def _has_excessive_repetition(self, text: str) -> bool:
        """Check for excessive repetition in text"""
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return False
            
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        # Check if any word appears too frequently
        max_count = max(word_counts.values())
        return max_count > len(words) * 0.15
    
    def _extract_specific_claims(self, text: str) -> List[str]:
        """Extract specific factual claims (numbers, dates, etc.)"""
        claims = []
        
        # Extract numbers
        numbers = re.findall(r'\b\d+\.?\d*\b', text)
        claims.extend(numbers)
        
        # Extract dates
        dates = re.findall(r'\b\d{4}\b|\b\d{1,2}/\d{1,2}/\d{4}\b', text)
        claims.extend(dates)
        
        # Extract specific scientific terms (capitalized)
        terms = re.findall(r'\b[A-Z][a-z]+\b', text)
        claims.extend(terms)
        
        return claims
    
    # Metric calculation methods (simplified implementations)
    async def _calculate_factual_accuracy(self, synthesized_answer: SynthesizedAnswer, retrieval_result: RetrievalResult) -> float:
        """Calculate factual accuracy score"""
        # Simplified - could use more sophisticated fact-checking
        return 0.8  # Placeholder
    
    async def _calculate_relevance_score(self, query_analysis: QueryAnalysis, synthesized_answer: SynthesizedAnswer) -> float:
        """Calculate relevance score"""
        # Based on entity and keyword overlap
        answer_text = synthesized_answer.answer.lower()
        
        entity_matches = sum(1 for entity in query_analysis.entities if entity.lower() in answer_text)
        keyword_matches = sum(1 for keyword in query_analysis.keywords if keyword in answer_text)
        
        total_terms = len(query_analysis.entities) + len(query_analysis.keywords)
        if total_terms == 0:
            return 0.8
            
        return (entity_matches + keyword_matches) / total_terms
    
    async def _calculate_educational_appropriateness(self, synthesized_answer: SynthesizedAnswer) -> float:
        """Calculate educational appropriateness score"""
        # Based on vocabulary level and complexity
        return 0.85  # Placeholder
    
    async def _calculate_language_quality(self, synthesized_answer: SynthesizedAnswer) -> float:
        """Calculate language quality score"""
        # Based on grammar, structure, clarity
        return 0.8  # Placeholder
    
    async def _calculate_completeness(self, query_analysis: QueryAnalysis, synthesized_answer: SynthesizedAnswer) -> float:
        """Calculate completeness score"""
        # Based on answer length and coverage
        answer_length = len(synthesized_answer.answer.split())
        
        if query_analysis.intent == 'definition':
            return min(answer_length / 50.0, 1.0)
        elif query_analysis.intent == 'explanation':
            return min(answer_length / 100.0, 1.0)
        else:
            return min(answer_length / 75.0, 1.0)
    
    async def _calculate_source_alignment(self, synthesized_answer: SynthesizedAnswer, retrieval_result: RetrievalResult) -> float:
        """Calculate how well answer aligns with sources"""
        # Based on content overlap and citation accuracy
        return 0.9  # Placeholder

"""
Query Processor Agent
====================

Analyzes and reformulates user questions to improve retrieval and generation.
Handles query expansion, intent detection, and language processing.
"""

import re
import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .base_agent import BaseAgent, AgentResult

@dataclass 
class QueryAnalysis:
    """Structure for query analysis results"""
    original_query: str
    processed_query: str
    intent: str
    entities: List[str]
    keywords: List[str]
    question_type: str
    complexity_score: float
    language: str

class QueryProcessorAgent(BaseAgent):
    """
    Agent responsible for analyzing and processing user queries.
    
    Capabilities:
    - Intent classification (definition, explanation, calculation, etc.)
    - Entity extraction (scientific terms, concepts)  
    - Query reformulation and expansion
    - Question type detection
    - Complexity assessment
    - Language detection and normalization
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("QueryProcessor", config)
        
        # Question type patterns
        self.question_patterns = {
            'definition': [r'\bwhat is\b', r'\bdefine\b', r'\bmeaning of\b'],
            'explanation': [r'\bhow does\b', r'\bexplain\b', r'\bwhy does\b', r'\bhow to\b'],
            'comparison': [r'\bdifference between\b', r'\bcompare\b', r'\bvs\b'],
            'calculation': [r'\bcalculate\b', r'\bfind the\b', r'\bsolve\b'],
            'listing': [r'\blist\b', r'\btypes of\b', r'\bkinds of\b'],
            'process': [r'\bsteps\b', r'\bprocess\b', r'\bprocedure\b']
        }
        
        # Scientific terms and concepts (can be expanded)
        self.science_terms = {
            'biology': ['cell', 'DNA', 'photosynthesis', 'respiration', 'enzyme', 'protein'],
            'chemistry': ['molecule', 'atom', 'compound', 'reaction', 'element', 'ion'],
            'physics': ['energy', 'force', 'velocity', 'acceleration', 'wave', 'frequency']
        }
        
        # Load any ML models for advanced processing
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize any ML models for query processing"""
        # Placeholder for loading pre-trained models
        # Could include: NER models, intent classifiers, etc.
        self.logger.info("Query processing models initialized")
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResult:
        """
        Main processing method for query analysis and reformulation.
        
        Args:
            input_data: The user's query string
            context: Additional context (conversation history, user profile, etc.)
            
        Returns:
            AgentResult containing QueryAnalysis
        """
        start_time = self._start_execution("query_processing")
        
        try:
            query = input_data.strip() if isinstance(input_data, str) else str(input_data)
            
            # Perform comprehensive query analysis
            analysis = await self._analyze_query(query, context or {})
            
            execution_time = self._end_execution(start_time, "query_processing", True)
            
            return AgentResult(
                success=True,
                data=analysis,
                metadata={
                    'agent': self.name,
                    'processing_steps': [
                        'language_detection',
                        'intent_classification', 
                        'entity_extraction',
                        'keyword_extraction',
                        'query_reformulation'
                    ]
                },
                execution_time=execution_time,
                confidence_score=analysis.complexity_score
            )
            
        except Exception as e:
            execution_time = self._end_execution(start_time, "query_processing", False)
            self.logger.error(f"Query processing failed: {e}")
            
            return AgentResult(
                success=False,
                data=None,
                metadata={'agent': self.name},
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _analyze_query(self, query: str, context: Dict[str, Any]) -> QueryAnalysis:
        """Perform comprehensive query analysis"""
        
        # Language detection (simple heuristic - can be enhanced with ML)
        language = self._detect_language(query)
        
        # Intent classification
        intent = self._classify_intent(query)
        
        # Question type detection
        question_type = self._detect_question_type(query)
        
        # Entity extraction
        entities = self._extract_entities(query)
        
        # Keyword extraction
        keywords = self._extract_keywords(query)
        
        # Query reformulation
        processed_query = await self._reformulate_query(query, intent, entities)
        
        # Complexity assessment
        complexity_score = self._assess_complexity(query, entities, keywords)
        
        return QueryAnalysis(
            original_query=query,
            processed_query=processed_query,
            intent=intent,
            entities=entities,
            keywords=keywords,
            question_type=question_type,
            complexity_score=complexity_score,
            language=language
        )
    
    def _detect_language(self, query: str) -> str:
        """Simple language detection (can be enhanced with proper ML models)"""
        # Basic Sinhala Unicode detection
        sinhala_chars = re.findall(r'[\u0D80-\u0DFF]', query)
        if len(sinhala_chars) > len(query) * 0.3:  # If >30% Sinhala characters
            return 'sinhala'
        return 'english'
    
    def _classify_intent(self, query: str) -> str:
        """Classify the intent of the query"""
        query_lower = query.lower()
        
        for intent, patterns in self.question_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    return intent
        
        return 'general'  # Default intent
    
    def _detect_question_type(self, query: str) -> str:
        """Detect the type of question"""
        query_lower = query.lower()
        
        if query_lower.startswith(('what', 'which')):
            return 'factual'
        elif query_lower.startswith(('how', 'why')):
            return 'explanatory'  
        elif query_lower.startswith('when'):
            return 'temporal'
        elif query_lower.startswith('where'):
            return 'spatial'
        elif '?' in query:
            return 'interrogative'
        else:
            return 'statement'
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract scientific entities and concepts"""
        entities = []
        query_lower = query.lower()
        
        # Search for known scientific terms
        for category, terms in self.science_terms.items():
            for term in terms:
                if term in query_lower:
                    entities.append(term)
        
        # Add any capitalized words (likely proper nouns/entities)
        capitalized_words = re.findall(r'\b[A-Z][a-z]+\b', query)
        entities.extend(capitalized_words)
        
        return list(set(entities))  # Remove duplicates
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract important keywords from the query"""
        # Remove stop words and extract meaningful terms
        stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by'}
        
        words = re.findall(r'\b\w+\b', query.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        return keywords
    
    async def _reformulate_query(self, query: str, intent: str, entities: List[str]) -> str:
        """Reformulate the query for better retrieval"""
        # Basic reformulation based on intent and entities
        reformulated = query
        
        # Add context based on intent
        if intent == 'definition' and entities:
            reformulated = f"Define {' '.join(entities)} in the context of science"
        elif intent == 'explanation':
            reformulated = f"Explain the process or mechanism of {query}"
        elif intent == 'comparison' and len(entities) >= 2:
            reformulated = f"Compare and contrast {' and '.join(entities)}"
        
        # Ensure the reformulated query is informative
        if len(reformulated.split()) < 3:
            reformulated = query  # Fall back to original
            
        return reformulated
    
    def _assess_complexity(self, query: str, entities: List[str], keywords: List[str]) -> float:
        """Assess the complexity of the query (0.0 to 1.0)"""
        complexity = 0.0
        
        # Length factor
        length_score = min(len(query.split()) / 20.0, 0.3)
        complexity += length_score
        
        # Entity factor
        entity_score = min(len(entities) / 5.0, 0.3)
        complexity += entity_score
        
        # Keyword diversity factor
        keyword_score = min(len(set(keywords)) / 10.0, 0.2)
        complexity += keyword_score
        
        # Technical terms factor
        technical_terms = sum(1 for entity in entities if any(entity in terms for terms in self.science_terms.values()))
        technical_score = min(technical_terms / 3.0, 0.2)
        complexity += technical_score
        
        return min(complexity, 1.0)
    
    async def expand_query(self, query: str, expansion_terms: List[str]) -> str:
        """Expand query with related terms"""
        expanded = query
        for term in expansion_terms:
            if term.lower() not in query.lower():
                expanded += f" {term}"
        return expanded

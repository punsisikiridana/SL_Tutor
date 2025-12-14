"""
Answer Synthesizer Agent
========================

Generates contextual responses by synthesizing information from retrieved documents.
Handles prompt engineering, answer generation, and source attribution.
"""

import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .base_agent import BaseAgent, AgentResult
from .query_processor import QueryAnalysis
from .document_retriever import RetrievalResult

@dataclass
class SynthesizedAnswer:
    """Structure for synthesized answer results"""
    answer: str
    sources: List[Dict[str, Any]]
    confidence_score: float
    reasoning: Optional[str] = None
    citations: Optional[List[str]] = None
    answer_type: Optional[str] = None

class AnswerSynthesizerAgent(BaseAgent):
    """
    Agent responsible for synthesizing answers from retrieved documents.
    
    Capabilities:
    - Context-aware prompt engineering
    - Multi-document synthesis
    - Source attribution and citation
    - Answer quality assessment
    - Different answer formats (short, detailed, step-by-step)
    - Language-specific generation
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("AnswerSynthesizer", config)
        
        self.max_context_length = config.get('max_context_length', 4000)
        self.citation_format = config.get('citation_format', 'numbered')
        self.answer_style = config.get('answer_style', 'educational')
        
        # Initialize prompt templates
        self._initialize_prompts()
        
        # Initialize LLM connection
        self._initialize_llm()
    
    def _initialize_prompts(self):
        """Initialize prompt templates for different answer types"""
        self.prompt_templates = {
            'definition': """Based on the provided context, define and explain the following concept clearly and concisely.

Context:
{context}

Question: {question}

Provide a clear definition followed by an explanation suitable for Grade 11 students. Include relevant examples if available in the context.

Answer:""",

            'explanation': """Using the provided context, explain the process or concept in detail.

Context:
{context}

Question: {question}

Provide a comprehensive explanation that helps a Grade 11 student understand the topic. Break down complex concepts into simpler parts and show relationships between different elements.

Answer:""",

            'comparison': """Based on the provided context, compare and contrast the given topics.

Context:
{context}

Question: {question}

Provide a structured comparison highlighting similarities and differences. Use clear organizational structure to help students understand the relationships.

Answer:""",

            'general': """Based on the provided context from the Grade 11 Science textbook, answer the following question accurately and comprehensively.

Context:
{context}

Question: {question}

Provide a clear, accurate answer that is appropriate for Grade 11 students. Use information only from the provided context and indicate if additional information would be helpful.

Answer:"""
        }
        
        self.citation_prompt = """

Sources used:
{sources}

Please refer to the indicated page numbers and sections for more detailed information."""

    def _initialize_llm(self):
        """Initialize LLM connection"""
        # Placeholder for LLM initialization
        # This would connect to your existing LLM setup (Together AI, local models, etc.)
        self.logger.info("Answer synthesis LLM initialized")
    
    async def process(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> AgentResult:
        """
        Main processing method for answer synthesis.
        
        Args:
            input_data: Dictionary containing QueryAnalysis and RetrievalResult
            context: Additional context including LLM settings
            
        Returns:
            AgentResult containing SynthesizedAnswer
        """
        start_time = self._start_execution("answer_synthesis")
        
        try:
            query_analysis = input_data.get('query_analysis')
            retrieval_result = input_data.get('retrieval_result')
            
            if not query_analysis or not retrieval_result:
                raise ValueError("Missing required input: query_analysis and retrieval_result")
            
            # Synthesize answer from retrieved documents
            synthesized_answer = await self._synthesize_answer(query_analysis, retrieval_result, context or {})
            
            execution_time = self._end_execution(start_time, "answer_synthesis", True)
            
            return AgentResult(
                success=True,
                data=synthesized_answer,
                metadata={
                    'agent': self.name,
                    'sources_used': len(synthesized_answer.sources),
                    'answer_length': len(synthesized_answer.answer),
                    'template_used': self._get_template_type(query_analysis.intent)
                },
                execution_time=execution_time,
                confidence_score=synthesized_answer.confidence_score
            )
            
        except Exception as e:
            execution_time = self._end_execution(start_time, "answer_synthesis", False)
            self.logger.error(f"Answer synthesis failed: {e}")
            
            return AgentResult(
                success=False,
                data=None,
                metadata={'agent': self.name},
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _synthesize_answer(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult, context: Dict[str, Any]) -> SynthesizedAnswer:
        """Synthesize answer from query analysis and retrieved documents"""
        
        # Prepare context from retrieved documents
        prepared_context = self._prepare_context(retrieval_result.chunks)
        
        # Select appropriate prompt template
        template_type = self._get_template_type(query_analysis.intent)
        prompt = self._build_prompt(query_analysis, prepared_context, template_type)
        
        # Generate answer using LLM
        answer = await self._generate_answer(prompt, context)
        
        # Prepare source citations
        sources = self._prepare_sources(retrieval_result.chunks)
        citations = self._generate_citations(sources)
        
        # Assess answer confidence
        confidence_score = self._assess_answer_confidence(query_analysis, retrieval_result, answer)
        
        # Add citations to answer if configured
        final_answer = self._add_citations_to_answer(answer, citations) if self.config.get('include_citations', True) else answer
        
        return SynthesizedAnswer(
            answer=final_answer,
            sources=sources,
            confidence_score=confidence_score,
            citations=citations,
            answer_type=template_type
        )
    
    def _prepare_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Prepare context string from retrieved document chunks"""
        context_parts = []
        current_length = 0
        
        for i, chunk in enumerate(chunks):
            content = chunk.get('content', '')
            metadata = chunk.get('metadata', {})
            
            # Add source information
            source_info = f"[Source {i+1}]"
            if metadata.get('page'):
                source_info += f" Page {metadata['page']}"
            if metadata.get('section'):
                source_info += f", Section: {metadata['section']}"
            
            chunk_text = f"{source_info}\n{content}\n"
            
            # Check length constraints
            if current_length + len(chunk_text) > self.max_context_length:
                break
                
            context_parts.append(chunk_text)
            current_length += len(chunk_text)
        
        return "\n".join(context_parts)
    
    def _get_template_type(self, intent: str) -> str:
        """Get appropriate template type based on query intent"""
        if intent in self.prompt_templates:
            return intent
        return 'general'
    
    def _build_prompt(self, query_analysis: QueryAnalysis, context: str, template_type: str) -> str:
        """Build the final prompt for answer generation"""
        template = self.prompt_templates[template_type]
        
        return template.format(
            context=context,
            question=query_analysis.original_query
        )
    
    async def _generate_answer(self, prompt: str, context: Dict[str, Any]) -> str:
        """Generate answer using LLM"""
        # Placeholder for actual LLM call
        # This would integrate with your existing LLM setup
        
        # Mock answer generation
        mock_answer = f"Based on the provided context, here is a comprehensive answer to your question. This response synthesizes information from the retrieved sources to provide accurate and educational content suitable for Grade 11 students."
        
        return mock_answer
    
    def _prepare_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prepare source information for citation"""
        sources = []
        
        for i, chunk in enumerate(chunks):
            metadata = chunk.get('metadata', {})
            
            source_info = {
                'id': i + 1,
                'content_preview': chunk.get('content', '')[:100] + '...' if len(chunk.get('content', '')) > 100 else chunk.get('content', ''),
                'page_number': metadata.get('page'),
                'section': metadata.get('section'),
                'textbook': metadata.get('textbook', 'Science Grade 11'),
                'confidence': chunk.get('score', 0.8)
            }
            
            sources.append(source_info)
        
        return sources
    
    def _generate_citations(self, sources: List[Dict[str, Any]]) -> List[str]:
        """Generate citation strings"""
        citations = []
        
        for source in sources:
            if self.citation_format == 'numbered':
                citation = f"[{source['id']}] {source['textbook']}"
                if source['page_number']:
                    citation += f", Page {source['page_number']}"
                if source['section']:
                    citation += f", {source['section']}"
            else:
                # Other citation formats can be added here
                citation = f"{source['textbook']} - Page {source['page_number']}"
            
            citations.append(citation)
        
        return citations
    
    def _assess_answer_confidence(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult, answer: str) -> float:
        """Assess confidence in the synthesized answer"""
        confidence = 0.0
        
        # Base confidence from retrieval scores
        if retrieval_result.scores:
            retrieval_confidence = max(retrieval_result.scores)
            confidence += retrieval_confidence * 0.4
        
        # Query complexity factor (simpler queries get higher confidence)
        complexity_factor = 1.0 - query_analysis.complexity_score
        confidence += complexity_factor * 0.3
        
        # Number of sources factor
        source_factor = min(len(retrieval_result.chunks) / 5.0, 0.2)
        confidence += source_factor
        
        # Answer length factor (reasonable length gets higher confidence)
        length_factor = min(len(answer.split()) / 100.0, 0.1)
        confidence += length_factor
        
        return min(confidence, 1.0)
    
    def _add_citations_to_answer(self, answer: str, citations: List[str]) -> str:
        """Add citation information to the answer"""
        if not citations:
            return answer
        
        citation_text = "\n\n" + self.citation_prompt.format(
            sources="\n".join(citations)
        )
        
        return answer + citation_text
    
    async def generate_multiple_formats(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult) -> Dict[str, SynthesizedAnswer]:
        """Generate answers in multiple formats (short, detailed, step-by-step)"""
        formats = {}
        
        # Short format
        short_context = {'answer_length': 'short', 'max_tokens': 100}
        formats['short'] = await self._synthesize_answer(query_analysis, retrieval_result, short_context)
        
        # Detailed format  
        detailed_context = {'answer_length': 'detailed', 'max_tokens': 300}
        formats['detailed'] = await self._synthesize_answer(query_analysis, retrieval_result, detailed_context)
        
        # Step-by-step format (for process questions)
        if query_analysis.intent in ['explanation', 'process']:
            stepwise_context = {'answer_format': 'stepwise', 'max_tokens': 400}
            formats['stepwise'] = await self._synthesize_answer(query_analysis, retrieval_result, stepwise_context)
        
        return formats

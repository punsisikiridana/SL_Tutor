"""
Multi-Agent Coordinator
=======================

Orchestrates the multi-agent RAG system by coordinating the flow between agents.
Manages the pipeline, handles errors, and optimizes the overall process.
"""

import asyncio
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .base_agent import BaseAgent, AgentResult, AgentStatus
from .query_processor import QueryProcessorAgent, QueryAnalysis
from .document_retriever import DocumentRetrieverAgent, RetrievalResult
from .answer_synthesizer import AnswerSynthesizerAgent, SynthesizedAnswer
from .quality_validator import QualityValidatorAgent, ValidationResult

@dataclass
class CoordinationResult:
    """Final result from the multi-agent coordination"""
    final_answer: str
    confidence_score: float
    sources: List[Dict[str, Any]]
    processing_metadata: Dict[str, Any]
    validation_passed: bool
    total_processing_time: float

class MultiAgentCoordinator(BaseAgent):
    """
    Coordinates the entire multi-agent RAG pipeline.
    
    Pipeline flow:
    1. Query Processing: Analyze and reformulate user query
    2. Document Retrieval: Retrieve relevant documents using multiple strategies  
    3. Answer Synthesis: Generate contextual answer from retrieved documents
    4. Quality Validation: Validate answer quality and educational appropriateness
    5. Final Processing: Apply any final adjustments and return result
    
    Features:
    - Parallel processing where possible
    - Error handling and fallback mechanisms
    - Performance monitoring and optimization
    - Adaptive processing based on query complexity
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("MultiAgentCoordinator", config)
        
        self.enable_quality_validation = config.get('enable_quality_validation', True)
        self.enable_parallel_processing = config.get('enable_parallel_processing', True)
        self.max_retries = config.get('max_retries', 2)
        self.timeout_seconds = config.get('timeout_seconds', 30)
        
        # Initialize all agents
        self._initialize_agents(config)
    
    def _initialize_agents(self, config: Dict[str, Any]):
        """Initialize all agents with their respective configurations"""
        
        # Extract agent-specific configs
        agent_configs = config.get('agent_configs', {})
        
        self.query_processor = QueryProcessorAgent(
            agent_configs.get('query_processor', {})
        )
        
        self.document_retriever = DocumentRetrieverAgent(
            agent_configs.get('document_retriever', {})
        )
        
        self.answer_synthesizer = AnswerSynthesizerAgent(
            agent_configs.get('answer_synthesizer', {})
        )
        
        if self.enable_quality_validation:
            self.quality_validator = QualityValidatorAgent(
                agent_configs.get('quality_validator', {})
            )
        
        self.agents = {
            'query_processor': self.query_processor,
            'document_retriever': self.document_retriever, 
            'answer_synthesizer': self.answer_synthesizer
        }
        
        if self.enable_quality_validation:
            self.agents['quality_validator'] = self.quality_validator
        
        self.logger.info(f"Initialized {len(self.agents)} agents")
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResult:
        """
        Main coordination method that orchestrates the entire pipeline.
        
        Args:
            input_data: User's question/query string
            context: Additional context including vector stores, LLM settings, etc.
            
        Returns:
            AgentResult containing CoordinationResult with final answer
        """
        start_time = self._start_execution("multi_agent_coordination")
        
        try:
            # Execute the multi-agent pipeline
            coordination_result = await self._execute_pipeline(input_data, context or {})
            
            execution_time = self._end_execution(start_time, "multi_agent_coordination", True)
            
            return AgentResult(
                success=True,
                data=coordination_result,
                metadata={
                    'agent': self.name,
                    'pipeline_stages_completed': len(coordination_result.processing_metadata),
                    'validation_passed': coordination_result.validation_passed,
                    'agents_used': list(self.agents.keys())
                },
                execution_time=execution_time,
                confidence_score=coordination_result.confidence_score
            )
            
        except Exception as e:
            execution_time = self._end_execution(start_time, "multi_agent_coordination", False)
            self.logger.error(f"Multi-agent coordination failed: {e}")
            
            # Return fallback result
            fallback_result = await self._generate_fallback_response(input_data, str(e))
            
            return AgentResult(
                success=False,
                data=fallback_result,
                metadata={'agent': self.name, 'fallback_used': True},
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _execute_pipeline(self, query: str, context: Dict[str, Any]) -> CoordinationResult:
        """Execute the complete multi-agent pipeline"""
        
        pipeline_start = time.time()
        processing_metadata = {}
        
        # Stage 1: Query Processing
        self.logger.info("Stage 1: Processing query")
        query_result = await self._execute_with_retry(
            self.query_processor.process, query, context
        )
        
        if not query_result.success:
            raise Exception(f"Query processing failed: {query_result.error_message}")
        
        query_analysis: QueryAnalysis = query_result.data
        processing_metadata['query_processing'] = {
            'execution_time': query_result.execution_time,
            'intent': query_analysis.intent,
            'complexity': query_analysis.complexity_score,
            'language': query_analysis.language
        }
        
        # Stage 2: Document Retrieval
        self.logger.info("Stage 2: Retrieving documents")
        retrieval_result = await self._execute_with_retry(
            self.document_retriever.process, query_analysis, context
        )
        
        if not retrieval_result.success:
            raise Exception(f"Document retrieval failed: {retrieval_result.error_message}")
        
        document_retrieval: RetrievalResult = retrieval_result.data
        processing_metadata['document_retrieval'] = {
            'execution_time': retrieval_result.execution_time,
            'strategy': document_retrieval.retrieval_strategy,
            'chunks_retrieved': len(document_retrieval.chunks),
            'avg_score': sum(document_retrieval.scores) / len(document_retrieval.scores) if document_retrieval.scores else 0
        }
        
        # Stage 3: Answer Synthesis
        self.logger.info("Stage 3: Synthesizing answer")
        synthesis_input = {
            'query_analysis': query_analysis,
            'retrieval_result': document_retrieval
        }
        
        synthesis_result = await self._execute_with_retry(
            self.answer_synthesizer.process, synthesis_input, context
        )
        
        if not synthesis_result.success:
            raise Exception(f"Answer synthesis failed: {synthesis_result.error_message}")
        
        synthesized_answer: SynthesizedAnswer = synthesis_result.data
        processing_metadata['answer_synthesis'] = {
            'execution_time': synthesis_result.execution_time,
            'answer_length': len(synthesized_answer.answer),
            'sources_used': len(synthesized_answer.sources),
            'template_type': synthesized_answer.answer_type
        }
        
        # Stage 4: Quality Validation (if enabled)
        validation_passed = True
        confidence_adjustment = 0.0
        
        if self.enable_quality_validation:
            self.logger.info("Stage 4: Validating answer quality")
            validation_input = {
                'query_analysis': query_analysis,
                'retrieval_result': document_retrieval,
                'synthesized_answer': synthesized_answer
            }
            
            validation_result = await self._execute_with_retry(
                self.quality_validator.process, validation_input, context
            )
            
            if validation_result.success:
                validation_data: ValidationResult = validation_result.data
                validation_passed = validation_data.is_valid
                confidence_adjustment = validation_data.confidence_adjustment
                
                processing_metadata['quality_validation'] = {
                    'execution_time': validation_result.execution_time,
                    'validation_passed': validation_passed,
                    'quality_score': validation_data.quality_score,
                    'issues_found': len(validation_data.issues_found)
                }
                
                # Handle validation failure
                if not validation_passed and self.config.get('strict_validation', False):
                    # Could implement retry with different parameters or fallback
                    self.logger.warning("Answer failed quality validation")
            else:
                self.logger.warning(f"Quality validation failed: {validation_result.error_message}")
                processing_metadata['quality_validation'] = {'error': validation_result.error_message}
        
        # Calculate final confidence score
        base_confidence = synthesized_answer.confidence_score
        final_confidence = max(0.0, min(1.0, base_confidence + confidence_adjustment))
        
        # Total processing time
        total_time = time.time() - pipeline_start
        
        return CoordinationResult(
            final_answer=synthesized_answer.answer,
            confidence_score=final_confidence,
            sources=synthesized_answer.sources,
            processing_metadata=processing_metadata,
            validation_passed=validation_passed,
            total_processing_time=total_time
        )
    
    async def _execute_with_retry(self, agent_method, *args, **kwargs) -> AgentResult:
        """Execute agent method with retry logic"""
        
        last_error = None
        
        for attempt in range(self.max_retries + 1):
            try:
                # Apply timeout
                result = await asyncio.wait_for(
                    agent_method(*args, **kwargs),
                    timeout=self.timeout_seconds
                )
                
                if result.success:
                    return result
                else:
                    last_error = result.error_message
                    if attempt < self.max_retries:
                        self.logger.warning(f"Agent method failed (attempt {attempt + 1}), retrying: {last_error}")
                        await asyncio.sleep(0.5)  # Brief delay before retry
                    
            except asyncio.TimeoutError:
                last_error = f"Agent method timed out after {self.timeout_seconds}s"
                if attempt < self.max_retries:
                    self.logger.warning(f"Agent method timed out (attempt {attempt + 1}), retrying")
                    await asyncio.sleep(0.5)
                    
            except Exception as e:
                last_error = str(e)
                if attempt < self.max_retries:
                    self.logger.warning(f"Agent method error (attempt {attempt + 1}), retrying: {e}")
                    await asyncio.sleep(0.5)
        
        # All retries failed
        return AgentResult(
            success=False,
            data=None,
            metadata={'retries_attempted': self.max_retries + 1},
            execution_time=0.0,
            error_message=last_error or "Unknown error"
        )
    
    async def _generate_fallback_response(self, query: str, error_msg: str) -> CoordinationResult:
        """Generate a fallback response when the pipeline fails"""
        
        fallback_answer = (
            f"I apologize, but I encountered an issue while processing your question: '{query}'. "
            f"Please try rephrasing your question or ask about a different topic. "
            f"If the problem persists, please contact support."
        )
        
        return CoordinationResult(
            final_answer=fallback_answer,
            confidence_score=0.1,  # Very low confidence for fallback
            sources=[],
            processing_metadata={'error': error_msg, 'fallback_used': True},
            validation_passed=False,
            total_processing_time=0.0
        )
    
    async def process_batch(self, queries: List[str], context: Dict[str, Any] = None) -> List[AgentResult]:
        """Process multiple queries in parallel (if enabled)"""
        
        if self.enable_parallel_processing:
            # Process queries in parallel
            tasks = [self.process(query, context) for query in queries]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Convert exceptions to failed AgentResults
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    fallback_result = await self._generate_fallback_response(queries[i], str(result))
                    processed_results.append(AgentResult(
                        success=False,
                        data=fallback_result,
                        metadata={'batch_processing': True},
                        execution_time=0.0,
                        error_message=str(result)
                    ))
                else:
                    processed_results.append(result)
            
            return processed_results
        else:
            # Process queries sequentially
            results = []
            for query in queries:
                result = await self.process(query, context)
                results.append(result)
            return results
    
    def get_agent_status(self) -> Dict[str, AgentStatus]:
        """Get status of all agents"""
        return {name: agent.status for name, agent in self.agents.items()}
    
    def get_pipeline_performance(self) -> Dict[str, Any]:
        """Get performance statistics for all agents"""
        performance = {}
        for name, agent in self.agents.items():
            performance[name] = agent.get_performance_stats()
        
        # Add coordinator stats
        performance['coordinator'] = self.get_performance_stats()
        
        return performance
    
    async def health_check(self) -> Dict[str, bool]:
        """Perform health check on all agents"""
        health_status = {}
        
        for name, agent in self.agents.items():
            try:
                health_status[name] = await asyncio.wait_for(
                    asyncio.create_task(asyncio.coroutine(agent.health_check)()),
                    timeout=5.0
                )
            except Exception as e:
                self.logger.error(f"Health check failed for {name}: {e}")
                health_status[name] = False
        
        return health_status
    
    def reset_all_agents(self):
        """Reset execution history for all agents"""
        for agent in self.agents.values():
            agent.reset_history()
        self.reset_history()
        self.logger.info("All agents reset")

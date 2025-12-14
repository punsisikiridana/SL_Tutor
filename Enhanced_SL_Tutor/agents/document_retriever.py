"""
Document Retriever Agent
========================

Handles multiple retrieval strategies for finding relevant document chunks.
Supports hybrid retrieval, reranking, and multi-vector approaches.
"""

import asyncio
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from .base_agent import BaseAgent, AgentResult
from .query_processor import QueryAnalysis

@dataclass
class RetrievalResult:
    """Structure for retrieval results"""
    chunks: List[Dict[str, Any]]
    scores: List[float]
    metadata: Dict[str, Any]
    retrieval_strategy: str
    total_candidates: int

@dataclass
class DocumentChunk:
    """Structure for document chunks with metadata"""
    content: str
    metadata: Dict[str, Any]
    page_number: Optional[int] = None
    section: Optional[str] = None
    textbook: Optional[str] = None
    embedding: Optional[np.ndarray] = None

class DocumentRetrieverAgent(BaseAgent):
    """
    Agent responsible for retrieving relevant documents using multiple strategies.
    
    Strategies:
    - Semantic retrieval using dense embeddings
    - Lexical retrieval using sparse representations  
    - Hybrid retrieval combining both approaches
    - Multi-vector retrieval using different embedding models
    - Parent-child retrieval for context preservation
    - Query expansion based retrieval
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("DocumentRetriever", config)
        
        self.retrieval_strategies = {
            'semantic': self._semantic_retrieval,
            'lexical': self._lexical_retrieval, 
            'hybrid': self._hybrid_retrieval,
            'multi_vector': self._multi_vector_retrieval,
            'parent_child': self._parent_child_retrieval
        }
        
        self.default_strategy = config.get('default_strategy', 'hybrid')
        self.max_chunks = config.get('max_chunks', 10)
        self.similarity_threshold = config.get('similarity_threshold', 0.7)
        
        # Initialize retrieval components
        self._initialize_retrievers()
    
    def _initialize_retrievers(self):
        """Initialize various retrieval components"""
        # Placeholder for initializing:
        # - Vector stores
        # - Embedding models
        # - Sparse retrievers (BM25)
        # - Rerankers
        
        self.logger.info("Document retrieval components initialized")
    
    async def process(self, input_data: QueryAnalysis, context: Dict[str, Any] = None) -> AgentResult:
        """
        Main processing method for document retrieval.
        
        Args:
            input_data: QueryAnalysis from QueryProcessorAgent
            context: Additional context including vector stores
            
        Returns:
            AgentResult containing RetrievalResult
        """
        start_time = self._start_execution("document_retrieval")
        
        try:
            # Get retrieval strategy from config or context
            strategy = context.get('retrieval_strategy', self.default_strategy) if context else self.default_strategy
            
            # Perform retrieval using specified strategy
            retrieval_result = await self._retrieve_documents(input_data, strategy, context or {})
            
            # Apply reranking if configured
            if self.config.get('enable_reranking', False):
                retrieval_result = await self._rerank_results(input_data, retrieval_result)
            
            execution_time = self._end_execution(start_time, "document_retrieval", True)
            
            return AgentResult(
                success=True,
                data=retrieval_result,
                metadata={
                    'agent': self.name,
                    'strategy_used': strategy,
                    'chunks_retrieved': len(retrieval_result.chunks),
                    'avg_score': np.mean(retrieval_result.scores) if retrieval_result.scores else 0
                },
                execution_time=execution_time,
                confidence_score=max(retrieval_result.scores) if retrieval_result.scores else 0
            )
            
        except Exception as e:
            execution_time = self._end_execution(start_time, "document_retrieval", False)
            self.logger.error(f"Document retrieval failed: {e}")
            
            return AgentResult(
                success=False,
                data=None,
                metadata={'agent': self.name},
                execution_time=execution_time,
                error_message=str(e)
            )
    
    async def _retrieve_documents(self, query_analysis: QueryAnalysis, strategy: str, context: Dict[str, Any]) -> RetrievalResult:
        """Retrieve documents using the specified strategy"""
        
        if strategy not in self.retrieval_strategies:
            raise ValueError(f"Unknown retrieval strategy: {strategy}")
        
        retrieval_func = self.retrieval_strategies[strategy]
        return await retrieval_func(query_analysis, context)
    
    async def _semantic_retrieval(self, query_analysis: QueryAnalysis, context: Dict[str, Any]) -> RetrievalResult:
        """Semantic retrieval using dense embeddings"""
        
        # Use processed query for better retrieval
        query = query_analysis.processed_query
        
        # Placeholder for actual semantic retrieval
        # This would integrate with your existing Chroma vector store
        chunks = await self._query_vector_store(query, context.get('vector_store'))
        
        return RetrievalResult(
            chunks=chunks,
            scores=[chunk.get('score', 0.8) for chunk in chunks],
            metadata={'query_used': query},
            retrieval_strategy='semantic',
            total_candidates=len(chunks)
        )
    
    async def _lexical_retrieval(self, query_analysis: QueryAnalysis, context: Dict[str, Any]) -> RetrievalResult:
        """Lexical retrieval using BM25 or similar sparse methods"""
        
        # Use keywords for lexical search
        keywords = ' '.join(query_analysis.keywords)
        
        # Placeholder for BM25 retrieval
        chunks = await self._bm25_search(keywords, context)
        
        return RetrievalResult(
            chunks=chunks,
            scores=[chunk.get('score', 0.7) for chunk in chunks],
            metadata={'keywords_used': keywords},
            retrieval_strategy='lexical', 
            total_candidates=len(chunks)
        )
    
    async def _hybrid_retrieval(self, query_analysis: QueryAnalysis, context: Dict[str, Any]) -> RetrievalResult:
        """Hybrid retrieval combining semantic and lexical approaches"""
        
        # Get results from both strategies
        semantic_task = self._semantic_retrieval(query_analysis, context)
        lexical_task = self._lexical_retrieval(query_analysis, context)
        
        semantic_result, lexical_result = await asyncio.gather(semantic_task, lexical_task)
        
        # Combine and rerank results
        combined_chunks = self._combine_retrieval_results([semantic_result, lexical_result])
        
        return RetrievalResult(
            chunks=combined_chunks['chunks'],
            scores=combined_chunks['scores'],
            metadata={
                'semantic_count': len(semantic_result.chunks),
                'lexical_count': len(lexical_result.chunks),
                'combination_method': 'weighted_fusion'
            },
            retrieval_strategy='hybrid',
            total_candidates=len(combined_chunks['chunks'])
        )
    
    async def _multi_vector_retrieval(self, query_analysis: QueryAnalysis, context: Dict[str, Any]) -> RetrievalResult:
        """Multi-vector retrieval using different embedding models"""
        
        # Placeholder for retrieving with multiple embedding models
        # Would integrate with different vector stores or embedding approaches
        
        chunks = await self._query_vector_store(query_analysis.processed_query, context.get('vector_store'))
        
        return RetrievalResult(
            chunks=chunks,
            scores=[chunk.get('score', 0.75) for chunk in chunks],
            metadata={'embedding_models_used': ['bge', 'e5']},  # Example
            retrieval_strategy='multi_vector',
            total_candidates=len(chunks)
        )
    
    async def _parent_child_retrieval(self, query_analysis: QueryAnalysis, context: Dict[str, Any]) -> RetrievalResult:
        """Parent-child retrieval for better context preservation"""
        
        # Retrieve smaller chunks but return larger parent documents
        small_chunks = await self._query_vector_store(query_analysis.processed_query, context.get('vector_store'), chunk_size='small')
        
        # Expand to parent chunks (placeholder logic)
        expanded_chunks = await self._expand_to_parents(small_chunks)
        
        return RetrievalResult(
            chunks=expanded_chunks,
            scores=[chunk.get('score', 0.8) for chunk in expanded_chunks],
            metadata={'expansion_method': 'parent_expansion'},
            retrieval_strategy='parent_child',
            total_candidates=len(expanded_chunks)
        )
    
    def _combine_retrieval_results(self, results: List[RetrievalResult]) -> Dict[str, Any]:
        """Combine multiple retrieval results with score fusion"""
        
        all_chunks = []
        chunk_scores = {}
        
        # Collect all chunks with their scores
        for result in results:
            for chunk, score in zip(result.chunks, result.scores):
                chunk_id = chunk.get('id', str(hash(chunk.get('content', ''))))
                
                if chunk_id in chunk_scores:
                    # Average scores for duplicate chunks
                    chunk_scores[chunk_id]['score'] = (chunk_scores[chunk_id]['score'] + score) / 2
                else:
                    chunk_scores[chunk_id] = {'chunk': chunk, 'score': score}
        
        # Sort by combined scores
        sorted_chunks = sorted(chunk_scores.values(), key=lambda x: x['score'], reverse=True)
        
        # Take top N chunks
        top_chunks = sorted_chunks[:self.max_chunks]
        
        return {
            'chunks': [item['chunk'] for item in top_chunks],
            'scores': [item['score'] for item in top_chunks]
        }
    
    async def _rerank_results(self, query_analysis: QueryAnalysis, retrieval_result: RetrievalResult) -> RetrievalResult:
        """Apply reranking to improve result relevance"""
        
        # Placeholder for cross-encoder reranking
        # Would use models like: 'cross-encoder/ms-marco-MiniLM-L-6-v2'
        
        query = query_analysis.processed_query
        
        # Simple reranking based on entity matching (placeholder)
        reranked_chunks = []
        reranked_scores = []
        
        for chunk, score in zip(retrieval_result.chunks, retrieval_result.scores):
            content = chunk.get('content', '').lower()
            
            # Boost score if entities are present in content
            entity_boost = sum(0.1 for entity in query_analysis.entities if entity.lower() in content)
            new_score = min(score + entity_boost, 1.0)
            
            reranked_chunks.append(chunk)
            reranked_scores.append(new_score)
        
        # Re-sort by new scores
        sorted_pairs = sorted(zip(reranked_chunks, reranked_scores), key=lambda x: x[1], reverse=True)
        reranked_chunks, reranked_scores = zip(*sorted_pairs) if sorted_pairs else ([], [])
        
        return RetrievalResult(
            chunks=list(reranked_chunks),
            scores=list(reranked_scores),
            metadata={**retrieval_result.metadata, 'reranked': True},
            retrieval_strategy=f"{retrieval_result.retrieval_strategy}_reranked",
            total_candidates=retrieval_result.total_candidates
        )
    
    async def _query_vector_store(self, query: str, vector_store, chunk_size: str = 'default') -> List[Dict[str, Any]]:
        """Query the vector store (placeholder for actual implementation)"""
        # This would integrate with your existing RAG system
        # For now, returning mock data
        
        mock_chunks = [
            {
                'content': f"Sample content related to: {query}",
                'metadata': {'page': 1, 'section': 'Introduction', 'textbook': 'Science G-11'},
                'score': 0.85,
                'id': f"chunk_{i}"
            }
            for i in range(min(self.max_chunks, 5))  # Mock 5 chunks
        ]
        
        return mock_chunks
    
    async def _bm25_search(self, keywords: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """BM25 lexical search (placeholder)"""
        # Placeholder for BM25 implementation
        mock_chunks = [
            {
                'content': f"BM25 result for keywords: {keywords}",
                'metadata': {'page': 2, 'section': 'Methods', 'textbook': 'Science G-11'},
                'score': 0.75,
                'id': f"bm25_chunk_{i}"
            }
            for i in range(min(self.max_chunks, 3))  # Mock 3 chunks
        ]
        
        return mock_chunks
    
    async def _expand_to_parents(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Expand small chunks to their parent documents (placeholder)"""
        # This would look up parent chunks based on document structure
        return chunks  # Placeholder implementation

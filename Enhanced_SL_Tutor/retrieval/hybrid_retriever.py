"""
Hybrid Retriever
===============

Combines semantic (dense) and lexical (sparse) retrieval for improved accuracy.
Implements fusion algorithms to merge results from different retrieval methods.
"""

import asyncio
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from rank_bm25 import BM25Okapi
import logging

@dataclass
class RetrievalScore:
    """Structure for storing retrieval scores"""
    chunk_id: str
    semantic_score: float
    lexical_score: float
    fused_score: float
    rank_semantic: int
    rank_lexical: int
    rank_fused: int

class HybridRetriever:
    """
    Hybrid retrieval system combining semantic and lexical approaches.
    
    Components:
    - Semantic retrieval using dense embeddings (existing Chroma store)
    - Lexical retrieval using BM25 sparse retrieval
    - Score fusion algorithms (RRF, weighted combination)
    - Result deduplication and ranking
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.fusion_method = config.get('fusion_method', 'rrf')  # 'rrf', 'weighted', 'max'
        self.semantic_weight = config.get('semantic_weight', 0.6)
        self.lexical_weight = config.get('lexical_weight', 0.4)
        self.rrf_k = config.get('rrf_k', 60)  # RRF parameter
        
        self.logger = logging.getLogger("HybridRetriever")
        
        # Initialize BM25 index (will be populated from document corpus)
        self.bm25_index = None
        self.document_corpus = []
        self.doc_metadata = {}
    
    def initialize_bm25_index(self, documents: List[Dict[str, Any]]):
        """Initialize BM25 index from document corpus"""
        
        self.document_corpus = []
        self.doc_metadata = {}
        
        for i, doc in enumerate(documents):
            content = doc.get('content', '')
            tokenized_doc = content.lower().split()
            
            self.document_corpus.append(tokenized_doc)
            self.doc_metadata[i] = {
                'content': content,
                'metadata': doc.get('metadata', {}),
                'id': doc.get('id', str(i))
            }
        
        # Create BM25 index
        self.bm25_index = BM25Okapi(self.document_corpus)
        self.logger.info(f"BM25 index initialized with {len(self.document_corpus)} documents")
    
    async def hybrid_search(self, query: str, vector_store, k: int = 10) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and lexical retrieval.
        
        Args:
            query: Search query
            vector_store: Vector store for semantic retrieval
            k: Number of results to return
            
        Returns:
            List of ranked documents with scores
        """
        
        # Perform both retrieval methods
        semantic_results = await self._semantic_search(query, vector_store, k * 2)
        lexical_results = await self._lexical_search(query, k * 2)
        
        # Fuse the results
        fused_results = self._fuse_results(semantic_results, lexical_results, k)
        
        return fused_results
    
    async def _semantic_search(self, query: str, vector_store, k: int) -> List[Tuple[str, float]]:
        """Perform semantic search using vector store"""
        
        # This would integrate with your existing Chroma vector store
        # For now, using placeholder implementation
        
        if vector_store is None:
            # Mock semantic results
            return [(f"semantic_doc_{i}", 0.9 - i * 0.1) for i in range(min(k, 5))]
        
        try:
            # Assuming vector_store has a similarity_search_with_score method
            results = vector_store.similarity_search_with_score(query, k=k)
            
            # Convert to (doc_id, score) format
            semantic_results = []
            for doc, score in results:
                doc_id = doc.metadata.get('id', str(hash(doc.page_content)))
                semantic_results.append((doc_id, float(score)))
            
            return semantic_results
            
        except Exception as e:
            self.logger.error(f"Semantic search failed: {e}")
            return []
    
    async def _lexical_search(self, query: str, k: int) -> List[Tuple[str, float]]:
        """Perform lexical search using BM25"""
        
        if self.bm25_index is None:
            self.logger.warning("BM25 index not initialized")
            return []
        
        # Tokenize query
        tokenized_query = query.lower().split()
        
        # Get BM25 scores
        scores = self.bm25_index.get_scores(tokenized_query)
        
        # Get top-k results
        top_indices = np.argsort(scores)[::-1][:k]
        
        lexical_results = []
        for idx in top_indices:
            if idx < len(self.doc_metadata):
                doc_id = self.doc_metadata[idx]['id']
                score = float(scores[idx])
                lexical_results.append((doc_id, score))
        
        return lexical_results
    
    def _fuse_results(self, semantic_results: List[Tuple[str, float]], 
                     lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Fuse semantic and lexical retrieval results"""
        
        if self.fusion_method == 'rrf':
            return self._reciprocal_rank_fusion(semantic_results, lexical_results, k)
        elif self.fusion_method == 'weighted':
            return self._weighted_fusion(semantic_results, lexical_results, k)
        elif self.fusion_method == 'max':
            return self._max_fusion(semantic_results, lexical_results, k)
        else:
            raise ValueError(f"Unknown fusion method: {self.fusion_method}")
    
    def _reciprocal_rank_fusion(self, semantic_results: List[Tuple[str, float]], 
                               lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Reciprocal Rank Fusion (RRF) algorithm"""
        
        # Create rank mappings
        semantic_ranks = {doc_id: rank + 1 for rank, (doc_id, _) in enumerate(semantic_results)}
        lexical_ranks = {doc_id: rank + 1 for rank, (doc_id, _) in enumerate(lexical_results)}
        
        # Calculate RRF scores
        all_doc_ids = set(semantic_ranks.keys()) | set(lexical_ranks.keys())
        rrf_scores = {}
        
        for doc_id in all_doc_ids:
            semantic_rank = semantic_ranks.get(doc_id, float('inf'))
            lexical_rank = lexical_ranks.get(doc_id, float('inf'))
            
            rrf_score = 0.0
            if semantic_rank != float('inf'):
                rrf_score += 1.0 / (self.rrf_k + semantic_rank)
            if lexical_rank != float('inf'):
                rrf_score += 1.0 / (self.rrf_k + lexical_rank)
            
            rrf_scores[doc_id] = rrf_score
        
        # Sort by RRF score and take top-k
        sorted_docs = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        # Build final results
        fused_results = []
        for doc_id, fused_score in sorted_docs:
            # Get original scores
            semantic_score = next((score for did, score in semantic_results if did == doc_id), 0.0)
            lexical_score = next((score for did, score in lexical_results if did == doc_id), 0.0)
            
            # Get document content
            doc_info = self._get_document_info(doc_id)
            
            result = {
                'id': doc_id,
                'content': doc_info['content'],
                'metadata': doc_info['metadata'],
                'score': fused_score,
                'semantic_score': semantic_score,
                'lexical_score': lexical_score,
                'fusion_method': 'rrf'
            }
            
            fused_results.append(result)
        
        return fused_results
    
    def _weighted_fusion(self, semantic_results: List[Tuple[str, float]], 
                        lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Weighted score fusion"""
        
        # Normalize scores to 0-1 range
        semantic_scores = self._normalize_scores([score for _, score in semantic_results])
        lexical_scores = self._normalize_scores([score for _, score in lexical_results])
        
        # Create score mappings
        semantic_map = {doc_id: semantic_scores[i] for i, (doc_id, _) in enumerate(semantic_results)}
        lexical_map = {doc_id: lexical_scores[i] for i, (doc_id, _) in enumerate(lexical_results)}
        
        # Calculate weighted scores
        all_doc_ids = set(semantic_map.keys()) | set(lexical_map.keys())
        weighted_scores = {}
        
        for doc_id in all_doc_ids:
            semantic_score = semantic_map.get(doc_id, 0.0)
            lexical_score = lexical_map.get(doc_id, 0.0)
            
            weighted_score = (
                semantic_score * self.semantic_weight + 
                lexical_score * self.lexical_weight
            )
            
            weighted_scores[doc_id] = weighted_score
        
        # Sort and take top-k
        sorted_docs = sorted(weighted_scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        # Build final results
        fused_results = []
        for doc_id, fused_score in sorted_docs:
            semantic_score = semantic_map.get(doc_id, 0.0)
            lexical_score = lexical_map.get(doc_id, 0.0)
            
            doc_info = self._get_document_info(doc_id)
            
            result = {
                'id': doc_id,
                'content': doc_info['content'],
                'metadata': doc_info['metadata'],
                'score': fused_score,
                'semantic_score': semantic_score,
                'lexical_score': lexical_score,
                'fusion_method': 'weighted'
            }
            
            fused_results.append(result)
        
        return fused_results
    
    def _max_fusion(self, semantic_results: List[Tuple[str, float]], 
                   lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Max score fusion"""
        
        # Normalize scores
        semantic_scores = self._normalize_scores([score for _, score in semantic_results])
        lexical_scores = self._normalize_scores([score for _, score in lexical_results])
        
        # Create score mappings
        semantic_map = {doc_id: semantic_scores[i] for i, (doc_id, _) in enumerate(semantic_results)}
        lexical_map = {doc_id: lexical_scores[i] for i, (doc_id, _) in enumerate(lexical_results)}
        
        # Take maximum score for each document
        all_doc_ids = set(semantic_map.keys()) | set(lexical_map.keys())
        max_scores = {}
        
        for doc_id in all_doc_ids:
            semantic_score = semantic_map.get(doc_id, 0.0)
            lexical_score = lexical_map.get(doc_id, 0.0)
            max_scores[doc_id] = max(semantic_score, lexical_score)
        
        # Sort and take top-k
        sorted_docs = sorted(max_scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        # Build final results
        fused_results = []
        for doc_id, fused_score in sorted_docs:
            semantic_score = semantic_map.get(doc_id, 0.0)
            lexical_score = lexical_map.get(doc_id, 0.0)
            
            doc_info = self._get_document_info(doc_id)
            
            result = {
                'id': doc_id,
                'content': doc_info['content'],
                'metadata': doc_info['metadata'],
                'score': fused_score,
                'semantic_score': semantic_score,
                'lexical_score': lexical_score,
                'fusion_method': 'max'
            }
            
            fused_results.append(result)
        
        return fused_results
    
    def _normalize_scores(self, scores: List[float]) -> List[float]:
        """Normalize scores to 0-1 range using min-max normalization"""
        
        if not scores:
            return []
        
        min_score = min(scores)
        max_score = max(scores)
        
        if max_score == min_score:
            return [1.0] * len(scores)  # All scores are the same
        
        normalized = [(score - min_score) / (max_score - min_score) for score in scores]
        return normalized
    
    def _get_document_info(self, doc_id: str) -> Dict[str, Any]:
        """Get document content and metadata by ID"""
        
        # Look up document by ID in metadata
        for idx, metadata in self.doc_metadata.items():
            if metadata['id'] == doc_id:
                return {
                    'content': metadata['content'],
                    'metadata': metadata['metadata']
                }
        
        # Fallback for unknown document IDs
        return {
            'content': f"Document {doc_id} (content not found)",
            'metadata': {'id': doc_id}
        }
    
    async def explain_retrieval(self, query: str, vector_store, k: int = 5) -> Dict[str, Any]:
        """
        Provide detailed explanation of retrieval process for analysis.
        
        Returns detailed breakdown of how results were retrieved and ranked.
        """
        
        # Get detailed results from both methods
        semantic_results = await self._semantic_search(query, vector_store, k * 2)
        lexical_results = await self._lexical_search(query, k * 2)
        
        # Calculate fusion with detailed tracking
        fusion_details = self._detailed_fusion_analysis(semantic_results, lexical_results, k)
        
        return {
            'query': query,
            'semantic_results': semantic_results,
            'lexical_results': lexical_results,
            'fusion_method': self.fusion_method,
            'fusion_details': fusion_details,
            'final_ranking': fusion_details['final_results']
        }
    
    def _detailed_fusion_analysis(self, semantic_results: List[Tuple[str, float]], 
                                 lexical_results: List[Tuple[str, float]], k: int) -> Dict[str, Any]:
        """Detailed analysis of fusion process for research purposes"""
        
        # Create detailed score tracking
        score_details = {}
        
        # Process semantic results
        for rank, (doc_id, score) in enumerate(semantic_results):
            if doc_id not in score_details:
                score_details[doc_id] = RetrievalScore(
                    chunk_id=doc_id,
                    semantic_score=score,
                    lexical_score=0.0,
                    fused_score=0.0,
                    rank_semantic=rank + 1,
                    rank_lexical=float('inf'),
                    rank_fused=0
                )
            else:
                score_details[doc_id].semantic_score = score
                score_details[doc_id].rank_semantic = rank + 1
        
        # Process lexical results
        for rank, (doc_id, score) in enumerate(lexical_results):
            if doc_id not in score_details:
                score_details[doc_id] = RetrievalScore(
                    chunk_id=doc_id,
                    semantic_score=0.0,
                    lexical_score=score,
                    fused_score=0.0,
                    rank_semantic=float('inf'),
                    rank_lexical=rank + 1,
                    rank_fused=0
                )
            else:
                score_details[doc_id].lexical_score = score
                score_details[doc_id].rank_lexical = rank + 1
        
        # Calculate fused scores based on method
        if self.fusion_method == 'rrf':
            for doc_id, score_info in score_details.items():
                rrf_score = 0.0
                if score_info.rank_semantic != float('inf'):
                    rrf_score += 1.0 / (self.rrf_k + score_info.rank_semantic)
                if score_info.rank_lexical != float('inf'):
                    rrf_score += 1.0 / (self.rrf_k + score_info.rank_lexical)
                score_info.fused_score = rrf_score
        
        elif self.fusion_method == 'weighted':
            # Normalize scores first
            semantic_scores = [info.semantic_score for info in score_details.values() if info.semantic_score > 0]
            lexical_scores = [info.lexical_score for info in score_details.values() if info.lexical_score > 0]
            
            semantic_normalized = self._normalize_scores(semantic_scores) if semantic_scores else []
            lexical_normalized = self._normalize_scores(lexical_scores) if lexical_scores else []
            
            # Create normalization mappings
            semantic_norm_map = {}
            lexical_norm_map = {}
            
            sem_idx = 0
            lex_idx = 0
            for doc_id, score_info in score_details.items():
                if score_info.semantic_score > 0 and sem_idx < len(semantic_normalized):
                    semantic_norm_map[doc_id] = semantic_normalized[sem_idx]
                    sem_idx += 1
                if score_info.lexical_score > 0 and lex_idx < len(lexical_normalized):
                    lexical_norm_map[doc_id] = lexical_normalized[lex_idx]
                    lex_idx += 1
            
            # Calculate weighted scores
            for doc_id, score_info in score_details.items():
                norm_semantic = semantic_norm_map.get(doc_id, 0.0)
                norm_lexical = lexical_norm_map.get(doc_id, 0.0)
                
                score_info.fused_score = (
                    norm_semantic * self.semantic_weight + 
                    norm_lexical * self.lexical_weight
                )
        
        # Sort by fused score and assign final ranks
        sorted_scores = sorted(score_details.values(), key=lambda x: x.fused_score, reverse=True)
        
        for rank, score_info in enumerate(sorted_scores):
            score_info.rank_fused = rank + 1
        
        # Take top-k and prepare final results
        top_k_scores = sorted_scores[:k]
        
        final_results = []
        for score_info in top_k_scores:
            doc_info = self._get_document_info(score_info.chunk_id)
            
            result = {
                'id': score_info.chunk_id,
                'content': doc_info['content'],
                'metadata': doc_info['metadata'], 
                'score': score_info.fused_score,
                'semantic_score': score_info.semantic_score,
                'lexical_score': score_info.lexical_score,
                'rank_semantic': score_info.rank_semantic,
                'rank_lexical': score_info.rank_lexical,
                'rank_fused': score_info.rank_fused
            }
            
            final_results.append(result)
        
        return {
            'score_details': {doc_id: score_info for doc_id, score_info in score_details.items()},
            'fusion_parameters': {
                'method': self.fusion_method,
                'semantic_weight': self.semantic_weight,
                'lexical_weight': self.lexical_weight,
                'rrf_k': self.rrf_k
            },
            'final_results': final_results
        }
    
    def _weighted_fusion(self, semantic_results: List[Tuple[str, float]], 
                        lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Simple weighted fusion of normalized scores"""
        
        # This is a simplified version of the detailed analysis above
        fusion_details = self._detailed_fusion_analysis(semantic_results, lexical_results, k)
        return fusion_details['final_results']
    
    def _max_fusion(self, semantic_results: List[Tuple[str, float]], 
                   lexical_results: List[Tuple[str, float]], k: int) -> List[Dict[str, Any]]:
        """Take maximum score from either method"""
        
        # Combine all results and take max score per document
        all_scores = {}
        
        for doc_id, score in semantic_results:
            all_scores[doc_id] = score
        
        for doc_id, score in lexical_results:
            if doc_id in all_scores:
                all_scores[doc_id] = max(all_scores[doc_id], score)
            else:
                all_scores[doc_id] = score
        
        # Sort and take top-k
        sorted_docs = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        final_results = []
        for doc_id, score in sorted_docs:
            doc_info = self._get_document_info(doc_id)
            
            result = {
                'id': doc_id,
                'content': doc_info['content'],
                'metadata': doc_info['metadata'],
                'score': score,
                'fusion_method': 'max'
            }
            
            final_results.append(result)
        
        return final_results
    
    def update_fusion_weights(self, semantic_weight: float, lexical_weight: float):
        """Update fusion weights for experimentation"""
        self.semantic_weight = semantic_weight
        self.lexical_weight = lexical_weight
        self.logger.info(f"Updated fusion weights: semantic={semantic_weight}, lexical={lexical_weight}")
    
    def get_retrieval_statistics(self) -> Dict[str, Any]:
        """Get statistics about the retrieval system"""
        
        return {
            'corpus_size': len(self.document_corpus),
            'bm25_initialized': self.bm25_index is not None,
            'fusion_method': self.fusion_method,
            'semantic_weight': self.semantic_weight,
            'lexical_weight': self.lexical_weight,
            'rrf_k': self.rrf_k
        }

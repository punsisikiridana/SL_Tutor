"""
Cross-Encoder Reranker
=====================

Reranks retrieved documents using cross-encoder models for improved relevance.
"""

from typing import List, Dict, Any, Optional
import logging
from sentence_transformers import CrossEncoder
import numpy as np


class CrossEncoderReranker:
    """
    Reranks documents using cross-encoder models.
    
    Cross-encoders jointly encode query and document, providing more accurate
    relevance scores than bi-encoders (semantic search). However, they're slower
    and can't be used for initial retrieval (requires O(n) comparisons).
    
    Use case:
    1. Retrieve top-20 with fast semantic/BM25 search
    2. Rerank top-20 to get best top-5 with cross-encoder
    
    This gives best of both worlds: fast retrieval + accurate ranking.
    """
    
    # Recommended models for reranking
    RERANKER_MODELS = {
        "ms-marco-minilm": "cross-encoder/ms-marco-MiniLM-L-6-v2",
        "ms-marco-tiny": "cross-encoder/ms-marco-TinyBERT-L-2-v2",
        "ms-marco-base": "cross-encoder/ms-marco-electra-base",
        "mmarco-minilm": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",  # Multilingual
    }
    
    def __init__(self, 
                 model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
                 device: str = "cpu",
                 max_length: int = 512):
        """
        Initialize reranker.
        
        Args:
            model_name: Cross-encoder model name
            device: 'cpu' or 'cuda'
            max_length: Maximum sequence length
        """
        self.logger = logging.getLogger("CrossEncoderReranker")
        
        self.model_name = model_name
        self.device = device
        self.max_length = max_length
        
        # Load model
        try:
            self.model = CrossEncoder(model_name, max_length=max_length, device=device)
            self.logger.info(f"Loaded reranker: {model_name}")
        except Exception as e:
            self.logger.error(f"Failed to load reranker: {e}")
            raise
    
    def rerank(self,
               query: str,
               documents: List[Dict[str, Any]],
               top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Rerank documents based on cross-encoder scores.
        
        Args:
            query: Search query
            documents: List of documents to rerank
            top_k: Number of top documents to return (None = all)
            
        Returns:
            Reranked documents with scores
        """
        if not documents:
            return []
        
        # Extract document texts
        doc_texts = []
        for doc in documents:
            text = doc.get('content', '') or doc.get('page_content', '')
            doc_texts.append(text)
        
        # Create query-document pairs
        pairs = [[query, text] for text in doc_texts]
        
        # Get cross-encoder scores
        try:
            scores = self.model.predict(pairs)
        except Exception as e:
            self.logger.error(f"Reranking failed: {e}")
            return documents  # Return original order on failure
        
        # Attach scores and sort
        reranked = []
        for doc, score in zip(documents, scores):
            doc_copy = doc.copy()
            doc_copy['rerank_score'] = float(score)
            reranked.append(doc_copy)
        
        # Sort by score (descending)
        reranked.sort(key=lambda x: x['rerank_score'], reverse=True)
        
        # Add final ranks
        for rank, doc in enumerate(reranked, 1):
            doc['final_rank'] = rank
        
        # Return top-k
        if top_k:
            return reranked[:top_k]
        return reranked
    
    def batch_rerank(self,
                     queries: List[str],
                     document_lists: List[List[Dict[str, Any]]],
                     top_k: Optional[int] = None) -> List[List[Dict[str, Any]]]:
        """
        Rerank multiple query-document lists.
        
        Args:
            queries: List of queries
            document_lists: List of document lists (one per query)
            top_k: Number of top documents per query
            
        Returns:
            List of reranked document lists
        """
        results = []
        
        for query, docs in zip(queries, document_lists):
            reranked = self.rerank(query, docs, top_k)
            results.append(reranked)
        
        return results
    
    @classmethod
    def create_from_key(cls, model_key: str, **kwargs) -> 'CrossEncoderReranker':
        """
        Create reranker from model key.
        
        Args:
            model_key: Short model key (e.g., 'ms-marco-minilm')
            **kwargs: Additional parameters
            
        Returns:
            CrossEncoderReranker instance
        """
        model_name = cls.RERANKER_MODELS.get(model_key, model_key)
        return cls(model_name=model_name, **kwargs)
    
    @classmethod
    def list_available_models(cls) -> List[str]:
        """List available reranker models"""
        return list(cls.RERANKER_MODELS.keys())


def rerank_with_cross_encoder(query: str,
                               documents: List[Dict[str, Any]],
                               model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
                               top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Convenience function for reranking.
    
    Args:
        query: Search query
        documents: Documents to rerank
        model_name: Cross-encoder model name
        top_k: Number of results to return
        
    Returns:
        Reranked documents
    """
    reranker = CrossEncoderReranker(model_name=model_name)
    return reranker.rerank(query, documents, top_k)



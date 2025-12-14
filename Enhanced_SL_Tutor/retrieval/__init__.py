"""
Retrieval Package
================

Advanced retrieval components for RAG experimentation.
"""

from .bm25_retriever import BM25Retriever, HybridRetriever, create_hybrid_retriever
from .reranker import CrossEncoderReranker, rerank_with_cross_encoder

try:
    from .hybrid_retriever import HybridSearchRetriever
except ImportError:
    HybridSearchRetriever = None

try:
    from .enhanced_chunking import (
        AdaptiveChunker,
        SemanticChunker,
        HierarchicalChunker
    )
except ImportError:
    AdaptiveChunker = None
    SemanticChunker = None
    HierarchicalChunker = None

__all__ = [
    'BM25Retriever',
    'HybridRetriever',
    'create_hybrid_retriever',
    'CrossEncoderReranker',
    'rerank_with_cross_encoder',
    'HybridSearchRetriever',
    'AdaptiveChunker',
    'SemanticChunker',
    'HierarchicalChunker',
]

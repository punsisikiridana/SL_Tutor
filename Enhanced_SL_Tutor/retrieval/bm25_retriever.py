"""
BM25 Retriever
==============

Lexical retrieval using BM25 algorithm for keyword-based search.
Complements semantic retrieval for hybrid approaches.
"""

from typing import List, Dict, Any, Optional
from rank_bm25 import BM25Okapi
import logging
from pathlib import Path
import pickle
import numpy as np


class BM25Retriever:
    """
    BM25-based lexical retriever for keyword matching.
    
    BM25 (Best Matching 25) is a probabilistic ranking function based on
    term frequency and inverse document frequency. It's particularly good
    at finding documents with exact keyword matches.
    
    Use cases:
    - Technical terms (e.g., "photosynthesis", "mitosis")
    - Specific facts (e.g., "Newton's laws")
    - Named entities (e.g., "DNA", "pH")
    
    Combines well with semantic retrieval for hybrid search.
    """
    
    def __init__(self, 
                 documents: Optional[List[Dict[str, Any]]] = None,
                 k1: float = 1.5,
                 b: float = 0.75):
        """
        Initialize BM25 retriever.
        
        Args:
            documents: List of document dicts with 'content' and 'metadata'
            k1: BM25 term frequency saturation parameter (default: 1.5)
            b: BM25 length normalization parameter (default: 0.75)
        """
        self.logger = logging.getLogger("BM25Retriever")
        
        self.k1 = k1
        self.b = b
        
        self.documents = documents or []
        self.tokenized_corpus = []
        self.bm25 = None
        
        if documents:
            self.index_documents(documents)
    
    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text for BM25.
        
        Args:
            text: Input text
            
        Returns:
            List of tokens (lowercased, split on whitespace)
        """
        # Simple tokenization - can be enhanced with nltk or spacy
        return text.lower().split()
    
    def index_documents(self, documents: List[Dict[str, Any]]):
        """
        Index documents for BM25 search.
        
        Args:
            documents: List of document dicts with 'content' key
        """
        self.logger.info(f"Indexing {len(documents)} documents for BM25...")
        
        self.documents = documents
        
        # Extract and tokenize document contents
        self.tokenized_corpus = []
        for doc in documents:
            content = doc.get('content', '') or doc.get('page_content', '')
            tokens = self.tokenize(content)
            self.tokenized_corpus.append(tokens)
        
        # Build BM25 index
        self.bm25 = BM25Okapi(
            self.tokenized_corpus,
            k1=self.k1,
            b=self.b
        )
        
        self.logger.info("BM25 indexing complete")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search documents using BM25.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of documents with BM25 scores
        """
        if not self.bm25:
            self.logger.warning("BM25 index not built")
            return []
        
        # Tokenize query
        query_tokens = self.tokenize(query)
        
        # Get BM25 scores
        scores = self.bm25.get_scores(query_tokens)
        
        # Get top-k indices
        top_k_indices = np.argsort(scores)[::-1][:k]
        
        # Build result list with scores
        results = []
        for idx in top_k_indices:
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['bm25_score'] = float(scores[idx])
                doc['rank'] = len(results) + 1
                results.append(doc)
        
        return results
    
    def save_index(self, filepath: str):
        """
        Save BM25 index to disk.
        
        Args:
            filepath: Path to save index
        """
        save_data = {
            'documents': self.documents,
            'tokenized_corpus': self.tokenized_corpus,
            'k1': self.k1,
            'b': self.b
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(save_data, f)
        
        self.logger.info(f"Saved BM25 index to {filepath}")
    
    @classmethod
    def load_index(cls, filepath: str) -> 'BM25Retriever':
        """
        Load BM25 index from disk.
        
        Args:
            filepath: Path to load index from
            
        Returns:
            BM25Retriever instance
        """
        with open(filepath, 'rb') as f:
            save_data = pickle.load(f)
        
        retriever = cls(k1=save_data['k1'], b=save_data['b'])
        retriever.documents = save_data['documents']
        retriever.tokenized_corpus = save_data['tokenized_corpus']
        retriever.bm25 = BM25Okapi(
            retriever.tokenized_corpus,
            k1=save_data['k1'],
            b=save_data['b']
        )
        
        logger = logging.getLogger("BM25Retriever")
        logger.info(f"Loaded BM25 index from {filepath}")
        
        return retriever
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the indexed corpus"""
        return {
            "num_documents": len(self.documents),
            "avg_doc_length": np.mean([len(tokens) for tokens in self.tokenized_corpus]) if self.tokenized_corpus else 0,
            "vocabulary_size": len(set(token for doc in self.tokenized_corpus for token in doc)) if self.tokenized_corpus else 0,
            "k1": self.k1,
            "b": self.b
        }


class HybridRetriever:
    """
    Hybrid retriever combining semantic and lexical search.
    
    Fusion methods:
    - RRF (Reciprocal Rank Fusion): rank-based fusion
    - Weighted: weight-based score combination
    - Linear: linear combination of scores
    """
    
    def __init__(self,
                 semantic_retriever,  # Chroma or similar
                 bm25_retriever: BM25Retriever,
                 fusion_method: str = "rrf",
                 semantic_weight: float = 0.7):
        """
        Initialize hybrid retriever.
        
        Args:
            semantic_retriever: Semantic retriever (Chroma, FAISS, etc.)
            bm25_retriever: BM25 lexical retriever
            fusion_method: 'rrf', 'weighted', or 'linear'
            semantic_weight: Weight for semantic scores (0-1, used if fusion='weighted')
        """
        self.logger = logging.getLogger("HybridRetriever")
        
        self.semantic_retriever = semantic_retriever
        self.bm25_retriever = bm25_retriever
        self.fusion_method = fusion_method
        self.semantic_weight = semantic_weight
        self.lexical_weight = 1.0 - semantic_weight
        
        self.logger.info(f"Initialized hybrid retriever: method={fusion_method}, weights={semantic_weight:.2f}/{self.lexical_weight:.2f}")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search using hybrid retrieval.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of fused and ranked documents
        """
        # Get results from both retrievers
        # For semantic retriever, we need to get more than k to account for fusion
        semantic_k = min(k * 2, 20)
        
        # Semantic search
        try:
            if hasattr(self.semantic_retriever, 'similarity_search_with_score'):
                semantic_results = self.semantic_retriever.similarity_search_with_score(query, k=semantic_k)
                semantic_docs = [
                    {
                        'content': doc.page_content,
                        'metadata': doc.metadata,
                        'semantic_score': float(score),
                        'source': 'semantic'
                    }
                    for doc, score in semantic_results
                ]
            else:
                # Fallback for retrievers without score
                semantic_results = self.semantic_retriever.get_relevant_documents(query)[:semantic_k]
                semantic_docs = [
                    {
                        'content': doc.page_content,
                        'metadata': doc.metadata,
                        'semantic_score': 1.0 - (i / len(semantic_results)),  # Approximation
                        'source': 'semantic'
                    }
                    for i, doc in enumerate(semantic_results)
                ]
        except Exception as e:
            self.logger.error(f"Semantic search failed: {e}")
            semantic_docs = []
        
        # BM25 search
        try:
            bm25_docs = self.bm25_retriever.search(query, k=semantic_k)
            for doc in bm25_docs:
                doc['source'] = 'bm25'
        except Exception as e:
            self.logger.error(f"BM25 search failed: {e}")
            bm25_docs = []
        
        # Fuse results
        if self.fusion_method == "rrf":
            fused_docs = self._reciprocal_rank_fusion(semantic_docs, bm25_docs, k)
        elif self.fusion_method == "weighted":
            fused_docs = self._weighted_fusion(semantic_docs, bm25_docs, k)
        elif self.fusion_method == "linear":
            fused_docs = self._linear_fusion(semantic_docs, bm25_docs, k)
        else:
            raise ValueError(f"Unknown fusion method: {self.fusion_method}")
        
        return fused_docs[:k]
    
    def _reciprocal_rank_fusion(self, 
                                semantic_docs: List[Dict[str, Any]],
                                bm25_docs: List[Dict[str, Any]],
                                k: int = 5,
                                rrf_k: int = 60) -> List[Dict[str, Any]]:
        """
        Reciprocal Rank Fusion (RRF).
        
        RRF formula: score = sum(1 / (k + rank_i))
        where k is a constant (typically 60) and rank_i is the rank in each list.
        
        Args:
            semantic_docs: Results from semantic search
            bm25_docs: Results from BM25 search
            k: Number of final results
            rrf_k: RRF constant (default: 60)
            
        Returns:
            Fused and ranked documents
        """
        # Create document score map
        doc_scores = {}
        doc_map = {}
        
        # Process semantic results
        for rank, doc in enumerate(semantic_docs, 1):
            doc_id = self._get_doc_id(doc)
            rrf_score = 1.0 / (rrf_k + rank)
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + rrf_score
            if doc_id not in doc_map:
                doc_map[doc_id] = doc
                doc_map[doc_id]['fusion_method'] = 'rrf'
                doc_map[doc_id]['semantic_rank'] = rank
        
        # Process BM25 results
        for rank, doc in enumerate(bm25_docs, 1):
            doc_id = self._get_doc_id(doc)
            rrf_score = 1.0 / (rrf_k + rank)
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + rrf_score
            if doc_id not in doc_map:
                doc_map[doc_id] = doc
                doc_map[doc_id]['fusion_method'] = 'rrf'
            doc_map[doc_id]['bm25_rank'] = rank
        
        # Sort by fused score
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build result list
        results = []
        for doc_id, score in sorted_docs[:k]:
            doc = doc_map[doc_id].copy()
            doc['hybrid_score'] = float(score)
            doc['final_rank'] = len(results) + 1
            results.append(doc)
        
        return results
    
    def _weighted_fusion(self,
                        semantic_docs: List[Dict[str, Any]],
                        bm25_docs: List[Dict[str, Any]],
                        k: int = 5) -> List[Dict[str, Any]]:
        """
        Weighted fusion of semantic and BM25 scores.
        
        Final score = semantic_weight * semantic_score + lexical_weight * bm25_score
        
        Args:
            semantic_docs: Results from semantic search
            bm25_docs: Results from BM25 search
            k: Number of final results
            
        Returns:
            Fused and ranked documents
        """
        doc_scores = {}
        doc_map = {}
        
        # Normalize semantic scores to [0, 1]
        if semantic_docs:
            max_semantic = max(doc.get('semantic_score', 0) for doc in semantic_docs)
            min_semantic = min(doc.get('semantic_score', 0) for doc in semantic_docs)
            semantic_range = max_semantic - min_semantic if max_semantic != min_semantic else 1.0
        else:
            semantic_range = 1.0
            min_semantic = 0
        
        # Normalize BM25 scores to [0, 1]
        if bm25_docs:
            max_bm25 = max(doc.get('bm25_score', 0) for doc in bm25_docs)
            min_bm25 = min(doc.get('bm25_score', 0) for doc in bm25_docs)
            bm25_range = max_bm25 - min_bm25 if max_bm25 != min_bm25 else 1.0
        else:
            bm25_range = 1.0
            min_bm25 = 0
        
        # Add semantic scores
        for doc in semantic_docs:
            doc_id = self._get_doc_id(doc)
            semantic_score = doc.get('semantic_score', 0)
            normalized_score = (semantic_score - min_semantic) / semantic_range
            weighted_score = self.semantic_weight * normalized_score
            
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + weighted_score
            if doc_id not in doc_map:
                doc_map[doc_id] = doc
                doc_map[doc_id]['fusion_method'] = 'weighted'
        
        # Add BM25 scores
        for doc in bm25_docs:
            doc_id = self._get_doc_id(doc)
            bm25_score = doc.get('bm25_score', 0)
            normalized_score = (bm25_score - min_bm25) / bm25_range
            weighted_score = self.lexical_weight * normalized_score
            
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + weighted_score
            if doc_id not in doc_map:
                doc_map[doc_id] = doc
                doc_map[doc_id]['fusion_method'] = 'weighted'
        
        # Sort and return top-k
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        results = []
        for doc_id, score in sorted_docs[:k]:
            doc = doc_map[doc_id].copy()
            doc['hybrid_score'] = float(score)
            doc['final_rank'] = len(results) + 1
            results.append(doc)
        
        return results
    
    def _linear_fusion(self,
                      semantic_docs: List[Dict[str, Any]],
                      bm25_docs: List[Dict[str, Any]],
                      k: int = 5) -> List[Dict[str, Any]]:
        """
        Linear combination of semantic and BM25 scores.
        
        Similar to weighted fusion but uses raw scores.
        
        Args:
            semantic_docs: Results from semantic search
            bm25_docs: Results from BM25 search
            k: Number of final results
            
        Returns:
            Fused and ranked documents
        """
        # Similar to weighted fusion but simpler
        return self._weighted_fusion(semantic_docs, bm25_docs, k)
    
    def _get_doc_id(self, doc: Dict[str, Any]) -> str:
        """
        Get unique document ID.
        
        Args:
            doc: Document dict
            
        Returns:
            Unique ID string
        """
        # Try multiple ID sources
        if 'id' in doc:
            return str(doc['id'])
        elif 'metadata' in doc and 'id' in doc['metadata']:
            return str(doc['metadata']['id'])
        elif 'content' in doc:
            # Use content hash as ID
            return str(hash(doc['content'][:100]))
        elif 'page_content' in doc:
            return str(hash(doc['page_content'][:100]))
        else:
            # Fallback: hash entire doc
            return str(hash(str(doc)))
    
    @classmethod
    def create_from_chroma(cls,
                          chroma_db,
                          fusion_method: str = "rrf",
                          semantic_weight: float = 0.7) -> 'HybridRetriever':
        """
        Create hybrid retriever from existing Chroma database.
        
        Args:
            chroma_db: Chroma vector database
            fusion_method: Fusion method to use
            semantic_weight: Weight for semantic scores
            
        Returns:
            HybridRetriever instance
        """
        logger = logging.getLogger("HybridRetriever")
        logger.info("Creating hybrid retriever from Chroma database...")
        
        # Get all documents from Chroma
        try:
            # Get collection
            collection = chroma_db._collection
            
            # Get all documents
            results = collection.get()
            
            # Build document list for BM25
            documents = []
            for i, doc_id in enumerate(results['ids']):
                doc = {
                    'id': doc_id,
                    'content': results['documents'][i] if i < len(results['documents']) else '',
                    'metadata': results['metadatas'][i] if i < len(results['metadatas']) else {}
                }
                documents.append(doc)
            
            logger.info(f"Extracted {len(documents)} documents from Chroma")
            
            # Create BM25 retriever
            bm25_retriever = BM25Retriever(documents=documents)
            
            # Create semantic retriever wrapper
            semantic_retriever = chroma_db.as_retriever()
            
            # Create hybrid retriever
            return cls(semantic_retriever, bm25_retriever, fusion_method, semantic_weight)
            
        except Exception as e:
            logger.error(f"Failed to create hybrid retriever: {e}")
            raise


# Convenience function
def create_hybrid_retriever(chroma_db,
                           fusion_method: str = "rrf",
                           semantic_weight: float = 0.7) -> HybridRetriever:
    """
    Convenience function to create hybrid retriever.
    
    Args:
        chroma_db: Chroma database
        fusion_method: 'rrf', 'weighted', or 'linear'
        semantic_weight: Weight for semantic (0-1)
        
    Returns:
        HybridRetriever instance
    """
    return HybridRetriever.create_from_chroma(chroma_db, fusion_method, semantic_weight)



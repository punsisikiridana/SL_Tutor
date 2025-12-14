"""
Embedding Manager
================

Manages multiple embedding models for systematic comparison.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import logging
import os
import numpy as np

@dataclass
class EmbeddingConfig:
    """Configuration for an embedding model"""
    model_name: str
    model_type: str = "huggingface"  # 'huggingface', 'openai', 'cohere'
    normalize: bool = True
    device: str = "cpu"
    batch_size: int = 32


class EmbeddingManager:
    """
    Manages embedding models for experimentation.
    
    Supports:
    - HuggingFace models (BGE, E5, multilingual)
    - OpenAI embeddings
    - Cohere embeddings
    """
    
    # Curated list of embedding models for experiments
    EMBEDDING_MODELS = {
        # BGE models (recommended for English)
        "bge-large-en": "BAAI/bge-large-en-v1.5",
        "bge-base-en": "BAAI/bge-base-en-v1.5",
        "bge-small-en": "BAAI/bge-small-en-v1.5",
        
        # E5 models
        "e5-large": "intfloat/e5-large-v2",
        "e5-base": "intfloat/e5-base-v2",
        "e5-small": "intfloat/e5-small-v2",
        
        # Multilingual models (for Sinhala)
        "multilingual-e5-large": "intfloat/multilingual-e5-large",
        "multilingual-e5-base": "intfloat/multilingual-e5-base",
        "paraphrase-multilingual-mpnet": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
        "labse": "sentence-transformers/LaBSE",
        
        # Lightweight models
        "all-minilm-l6": "sentence-transformers/all-MiniLM-L6-v2",
        "all-minilm-l12": "sentence-transformers/all-MiniLM-L12-v2",
    }
    
    def __init__(self, config: EmbeddingConfig):
        """
        Initialize embedding manager.
        
        Args:
            config: Embedding configuration
        """
        self.config = config
        self.logger = logging.getLogger("EmbeddingManager")
        
        self.model = None
        self.embedding_dim = None
        
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the embedding model"""
        
        if self.config.model_type == "huggingface":
            self._initialize_huggingface()
        elif self.config.model_type == "openai":
            self._initialize_openai()
        elif self.config.model_type == "cohere":
            self._initialize_cohere()
        else:
            raise ValueError(f"Unsupported model type: {self.config.model_type}")
    
    def _initialize_huggingface(self):
        """Initialize HuggingFace embedding model"""
        try:
            from langchain_community.embeddings import HuggingFaceBgeEmbeddings
            
            model_kwargs = {'device': self.config.device}
            encode_kwargs = {'normalize_embeddings': self.config.normalize}
            
            self.model = HuggingFaceBgeEmbeddings(
                model_name=self.config.model_name,
                model_kwargs=model_kwargs,
                encode_kwargs=encode_kwargs,
            )
            
            # Get embedding dimension
            test_embed = self.model.embed_query("test")
            self.embedding_dim = len(test_embed)
            
            self.logger.info(f"Initialized HuggingFace model: {self.config.model_name}")
            self.logger.info(f"Embedding dimension: {self.embedding_dim}")
            
        except ImportError:
            self.logger.error("HuggingFace embeddings not available")
            raise
    
    def _initialize_openai(self):
        """Initialize OpenAI embedding model"""
        try:
            from langchain_openai import OpenAIEmbeddings
            
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found")
            
            self.model = OpenAIEmbeddings(
                model=self.config.model_name,
                api_key=api_key
            )
            
            self.logger.info(f"Initialized OpenAI embeddings: {self.config.model_name}")
            
        except ImportError:
            self.logger.error("OpenAI embeddings not available")
            raise
    
    def _initialize_cohere(self):
        """Initialize Cohere embedding model"""
        try:
            from langchain_community.embeddings import CohereEmbeddings
            
            api_key = os.getenv("COHERE_API_KEY")
            if not api_key:
                raise ValueError("COHERE_API_KEY not found")
            
            self.model = CohereEmbeddings(
                model=self.config.model_name,
                cohere_api_key=api_key
            )
            
            self.logger.info(f"Initialized Cohere embeddings: {self.config.model_name}")
            
        except ImportError:
            self.logger.error("Cohere embeddings not available")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed multiple documents.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        return self.model.embed_documents(texts)
    
    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query.
        
        Args:
            text: Query text
            
        Returns:
            Embedding vector
        """
        return self.model.embed_query(text)
    
    def compute_similarity(self, query_embedding: List[float], 
                          doc_embeddings: List[List[float]]) -> List[float]:
        """
        Compute cosine similarity between query and documents.
        
        Args:
            query_embedding: Query embedding vector
            doc_embeddings: List of document embedding vectors
            
        Returns:
            List of similarity scores
        """
        query_vec = np.array(query_embedding)
        doc_vecs = np.array(doc_embeddings)
        
        # Cosine similarity (assuming normalized embeddings)
        if self.config.normalize:
            similarities = np.dot(doc_vecs, query_vec)
        else:
            # Manual cosine similarity
            query_norm = np.linalg.norm(query_vec)
            doc_norms = np.linalg.norm(doc_vecs, axis=1)
            similarities = np.dot(doc_vecs, query_vec) / (doc_norms * query_norm + 1e-10)
        
        return similarities.tolist()
    
    @classmethod
    def list_available_models(cls) -> List[str]:
        """List all available embedding models"""
        return list(cls.EMBEDDING_MODELS.keys())
    
    @classmethod
    def get_model_full_name(cls, model_key: str) -> str:
        """Get full model name from key"""
        return cls.EMBEDDING_MODELS.get(model_key, model_key)
    
    @classmethod
    def create_from_key(cls, model_key: str, **kwargs) -> 'EmbeddingManager':
        """
        Create embedding manager from model key.
        
        Args:
            model_key: Short model key (e.g., 'bge-large-en')
            **kwargs: Additional EmbeddingConfig parameters
            
        Returns:
            EmbeddingManager instance
        """
        model_name = cls.get_model_full_name(model_key)
        
        config = EmbeddingConfig(
            model_name=model_name,
            **kwargs
        )
        
        return cls(config)


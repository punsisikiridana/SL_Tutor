"""
LLM Manager
===========

Multi-model LLM management for systematic experimentation.
Supports Together.ai, OpenAI, and local models with unified interface.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import logging
import os
from pathlib import Path
import time

@dataclass
class ModelConfig:
    """Configuration for an LLM model"""
    provider: str  # 'together', 'openai', 'local'
    model_name: str
    temperature: float = 0.2
    max_tokens: int = 512
    top_p: float = 0.95
    api_key: Optional[str] = None
    model_path: Optional[str] = None  # For local models


class LLMManager:
    """
    Unified interface for multiple LLM providers.
    
    Supports:
    - Together.ai (primary for experimentation)
    - OpenAI (for comparison)
    - Local models via llama.cpp/ctransformers
    
    Features:
    - Model switching without code changes
    - Token usage tracking
    - Cost estimation
    - Rate limiting
    """
    
    # Together.ai model catalog for experiments
    TOGETHER_MODELS = {
        # Free tier models
        "llama-3.3-70b-free": "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
        "llama-3.1-8b": "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
        "llama-3.1-70b": "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        "llama-3.1-405b": "meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo",
        "mistral-7b": "mistralai/Mistral-7B-Instruct-v0.3",
        "mixtral-8x7b": "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "qwen-2.5-7b": "Qwen/Qwen2.5-7B-Instruct-Turbo",
        "qwen-2.5-72b": "Qwen/Qwen2.5-72B-Instruct-Turbo",
        "qwq-32b": "Qwen/QwQ-32B-Preview",
        
        # Multilingual models (for Sinhala)
        "llama-3.1-8b-multilingual": "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
        "aya-23-8b": "CohereForAI/aya-23-8B",
        "aya-23-35b": "CohereForAI/aya-23-35B",
    }
    
    # Approximate pricing (per 1M tokens) - Together.ai rates
    MODEL_PRICING = {
        "llama-3.3-70b-free": 0.0,  # Free tier
        "llama-3.1-8b": 0.18,
        "llama-3.1-70b": 0.88,
        "llama-3.1-405b": 3.50,
        "mistral-7b": 0.20,
        "mixtral-8x7b": 0.60,
        "qwen-2.5-7b": 0.30,
        "qwen-2.5-72b": 1.20,
        "qwq-32b": 1.00,
        "aya-23-8b": 0.30,
        "aya-23-35b": 1.00,
    }
    
    def __init__(self, config: ModelConfig):
        """
        Initialize LLM manager.
        
        Args:
            config: Model configuration
        """
        self.config = config
        self.logger = logging.getLogger("LLMManager")
        
        # Initialize provider
        self.provider = None
        self.model = None
        
        # Usage tracking
        self.total_tokens = 0
        self.total_cost = 0.0
        self.query_count = 0
        
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the appropriate LLM provider"""
        
        if self.config.provider == "together":
            self._initialize_together()
        elif self.config.provider == "openai":
            self._initialize_openai()
        elif self.config.provider == "local":
            self._initialize_local()
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")
    
    def _initialize_together(self):
        """Initialize Together.ai provider"""
        try:
            from langchain_together import ChatTogether
            
            api_key = self.config.api_key or os.getenv("TOGETHER_API_KEY")
            if not api_key:
                raise ValueError("TOGETHER_API_KEY not found in config or environment")
            
            self.model = ChatTogether(
                model=self.config.model_name,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                top_p=self.config.top_p,
                together_api_key=api_key
            )
            
            self.provider = "together"
            self.logger.info(f"Initialized Together.ai model: {self.config.model_name}")
            
        except ImportError:
            self.logger.error("langchain_together not installed")
            raise
    
    def _initialize_openai(self):
        """Initialize OpenAI provider"""
        try:
            from langchain_openai import ChatOpenAI
            
            api_key = self.config.api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found")
            
            self.model = ChatOpenAI(
                model=self.config.model_name,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                api_key=api_key
            )
            
            self.provider = "openai"
            self.logger.info(f"Initialized OpenAI model: {self.config.model_name}")
            
        except ImportError:
            self.logger.error("langchain_openai not installed")
            raise
    
    def _initialize_local(self):
        """Initialize local model via ctransformers"""
        try:
            from langchain.llms import CTransformers
            
            if not self.config.model_path:
                raise ValueError("model_path required for local models")
            
            self.model = CTransformers(
                model=self.config.model_path,
                model_type="llama",  # Or auto-detect
                config={
                    'max_new_tokens': self.config.max_tokens,
                    'temperature': self.config.temperature,
                    'context_length': 4096
                }
            )
            
            self.provider = "local"
            self.logger.info(f"Initialized local model: {self.config.model_path}")
            
        except ImportError:
            self.logger.error("ctransformers not installed")
            raise
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate response from LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            
        Returns:
            Dictionary with response text, tokens used, and metadata
        """
        start_time = time.time()
        
        try:
            if self.provider in ["together", "openai"]:
                # Chat models
                from langchain.schema import HumanMessage, SystemMessage
                
                messages = []
                if system_prompt:
                    messages.append(SystemMessage(content=system_prompt))
                messages.append(HumanMessage(content=prompt))
                
                response = self.model.invoke(messages)
                response_text = response.content
                
            else:
                # Local model
                full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
                response_text = self.model(full_prompt)
            
            # Track usage
            elapsed_time = time.time() - start_time
            self.query_count += 1
            
            # Estimate tokens (rough approximation)
            estimated_tokens = len(prompt.split()) * 1.3 + len(response_text.split()) * 1.3
            self.total_tokens += estimated_tokens
            
            # Estimate cost
            cost = self._estimate_cost(estimated_tokens)
            self.total_cost += cost
            
            return {
                "response": response_text,
                "estimated_tokens": int(estimated_tokens),
                "cost_usd": cost,
                "latency_ms": elapsed_time * 1000,
                "model": self.config.model_name,
                "provider": self.provider
            }
            
        except Exception as e:
            self.logger.error(f"Generation failed: {e}")
            raise
    
    def _estimate_cost(self, tokens: float) -> float:
        """Estimate cost based on token usage"""
        
        # Get pricing for model
        model_key = None
        for key, full_name in self.TOGETHER_MODELS.items():
            if full_name == self.config.model_name:
                model_key = key
                break
        
        if model_key and model_key in self.MODEL_PRICING:
            cost_per_1m = self.MODEL_PRICING[model_key]
            return (tokens / 1_000_000) * cost_per_1m
        
        # Default pricing if unknown
        return (tokens / 1_000_000) * 0.60
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            "total_queries": self.query_count,
            "total_tokens": self.total_tokens,
            "total_cost_usd": self.total_cost,
            "avg_tokens_per_query": self.total_tokens / max(self.query_count, 1)
        }
    
    @classmethod
    def list_available_models(cls, provider: str = "together") -> List[str]:
        """List available models for a provider"""
        if provider == "together":
            return list(cls.TOGETHER_MODELS.keys())
        return []
    
    @classmethod
    def get_model_full_name(cls, model_key: str) -> str:
        """Get full model name from key"""
        return cls.TOGETHER_MODELS.get(model_key, model_key)
    
    @classmethod
    def create_from_key(cls, model_key: str, **kwargs) -> 'LLMManager':
        """
        Create LLM manager from model key.
        
        Args:
            model_key: Short model key (e.g., 'llama-3.1-70b')
            **kwargs: Additional ModelConfig parameters
            
        Returns:
            LLMManager instance
        """
        model_name = cls.get_model_full_name(model_key)
        
        config = ModelConfig(
            provider="together",
            model_name=model_name,
            **kwargs
        )
        
        return cls(config)


class ModelRotator:
    """
    Manages rotation through multiple models for comparative testing.
    
    Useful for A/B testing and systematic model comparison.
    """
    
    def __init__(self, model_configs: List[ModelConfig]):
        """
        Initialize model rotator.
        
        Args:
            model_configs: List of model configurations to rotate through
        """
        self.model_configs = model_configs
        self.current_index = 0
        self.model_managers = {}
        self.logger = logging.getLogger("ModelRotator")
    
    def get_current_manager(self) -> LLMManager:
        """Get the current model manager"""
        config = self.model_configs[self.current_index]
        config_key = f"{config.provider}_{config.model_name}"
        
        if config_key not in self.model_managers:
            self.model_managers[config_key] = LLMManager(config)
        
        return self.model_managers[config_key]
    
    def rotate(self):
        """Rotate to the next model"""
        self.current_index = (self.current_index + 1) % len(self.model_configs)
        self.logger.info(f"Rotated to model {self.current_index + 1}/{len(self.model_configs)}")
    
    def get_all_usage_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get usage stats for all models"""
        return {
            key: manager.get_usage_stats() 
            for key, manager in self.model_managers.items()
        }


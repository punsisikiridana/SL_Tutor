"""
Configuration Manager
====================

Central configuration management for the Enhanced SL Tutor system.
Handles experiment configurations, model settings, and system parameters.
"""

import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class ExperimentConfig:
    """Configuration for a specific experiment"""
    experiment_id: str
    description: str
    
    # Model configurations
    embedding_model: str
    llm_model: str
    llm_temperature: float
    llm_max_tokens: int
    
    # Retrieval configurations
    retrieval_strategy: str
    chunk_size: int
    chunk_overlap: int
    max_chunks: int
    similarity_threshold: float
    enable_reranking: bool
    
    # Agent configurations
    enable_quality_validation: bool
    enable_parallel_processing: bool
    citation_format: str
    answer_style: str
    
    # Language settings
    language: str
    enable_translation: bool
    
    # Performance settings
    timeout_seconds: int
    max_retries: int
    
    # Evaluation settings
    enable_evaluation: bool
    evaluation_metrics: List[str]

class ConfigManager:
    """
    Manages configurations for experiments and system settings.
    
    Features:
    - Load/save experiment configurations
    - Generate configuration variations for A/B testing
    - Validate configuration parameters
    - Provide default configurations
    """
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Create subdirectories for different config types
        (self.config_dir / "experiments").mkdir(exist_ok=True)
        (self.config_dir / "models").mkdir(exist_ok=True)
        (self.config_dir / "presets").mkdir(exist_ok=True)
        
        self.default_config = self._create_default_config()
    
    def _create_default_config(self) -> ExperimentConfig:
        """Create default experiment configuration"""
        return ExperimentConfig(
            experiment_id="default",
            description="Default configuration for Enhanced SL Tutor",
            
            # Model configurations
            embedding_model="BAAI/bge-large-en-v1.5",
            llm_model="meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
            llm_temperature=0.2,
            llm_max_tokens=512,
            
            # Retrieval configurations
            retrieval_strategy="hybrid",
            chunk_size=500,
            chunk_overlap=50,
            max_chunks=10,
            similarity_threshold=0.7,
            enable_reranking=True,
            
            # Agent configurations
            enable_quality_validation=True,
            enable_parallel_processing=True,
            citation_format="numbered",
            answer_style="educational",
            
            # Language settings
            language="english",
            enable_translation=False,
            
            # Performance settings
            timeout_seconds=30,
            max_retries=2,
            
            # Evaluation settings
            enable_evaluation=True,
            evaluation_metrics=["precision", "recall", "bleu", "rouge"]
        )
    
    def save_config(self, config: ExperimentConfig, filename: Optional[str] = None) -> str:
        """Save experiment configuration to file"""
        if filename is None:
            filename = f"{config.experiment_id}.json"
        
        filepath = self.config_dir / "experiments" / filename
        
        with open(filepath, 'w') as f:
            json.dump(asdict(config), f, indent=2)
        
        return str(filepath)
    
    def load_config(self, experiment_id: str) -> ExperimentConfig:
        """Load experiment configuration from file"""
        filepath = self.config_dir / "experiments" / f"{experiment_id}.json"
        
        if not filepath.exists():
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            config_dict = json.load(f)
        
        return ExperimentConfig(**config_dict)
    
    def create_experiment_variant(self, base_config: ExperimentConfig, 
                                variants: Dict[str, Any], 
                                variant_id: str) -> ExperimentConfig:
        """Create a variant of an existing configuration"""
        
        # Start with base config
        config_dict = asdict(base_config)
        
        # Apply variants
        config_dict.update(variants)
        config_dict['experiment_id'] = variant_id
        config_dict['description'] = f"Variant of {base_config.experiment_id}: {variant_id}"
        
        return ExperimentConfig(**config_dict)
    
    def generate_ablation_configs(self, base_config: ExperimentConfig) -> List[ExperimentConfig]:
        """Generate configurations for ablation studies"""
        ablation_configs = []
        
        # Embedding model ablations
        embedding_models = [
            "BAAI/bge-large-en-v1.5",
            "BAAI/bge-base-en-v1.5", 
            "sentence-transformers/all-MiniLM-L6-v2",
            "intfloat/e5-large-v2"
        ]
        
        for model in embedding_models:
            config = self.create_experiment_variant(
                base_config,
                {"embedding_model": model},
                f"embedding_{model.split('/')[-1]}"
            )
            ablation_configs.append(config)
        
        # Retrieval strategy ablations
        retrieval_strategies = ["semantic", "lexical", "hybrid", "multi_vector"]
        
        for strategy in retrieval_strategies:
            config = self.create_experiment_variant(
                base_config,
                {"retrieval_strategy": strategy},
                f"retrieval_{strategy}"
            )
            ablation_configs.append(config)
        
        # Chunk size ablations
        chunk_sizes = [256, 512, 1024]
        
        for size in chunk_sizes:
            config = self.create_experiment_variant(
                base_config,
                {"chunk_size": size, "chunk_overlap": size // 10},
                f"chunk_size_{size}"
            )
            ablation_configs.append(config)
        
        # LLM temperature ablations
        temperatures = [0.0, 0.2, 0.5, 0.8]
        
        for temp in temperatures:
            config = self.create_experiment_variant(
                base_config,
                {"llm_temperature": temp},
                f"temperature_{temp}"
            )
            ablation_configs.append(config)
        
        return ablation_configs
    
    def generate_model_comparison_configs(self) -> List[ExperimentConfig]:
        """Generate configurations for comparing different models"""
        base = self.default_config
        
        # LLM model comparisons
        llm_models = [
            "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
            "meta-llama/Llama-3.1-8B-Instruct-Turbo",
            "mistralai/Mistral-7B-Instruct-v0.2",
            "google/gemma-2-9b-it"
        ]
        
        configs = []
        for model in llm_models:
            config = self.create_experiment_variant(
                base,
                {"llm_model": model},
                f"llm_{model.split('/')[-1]}"
            )
            configs.append(config)
        
        return configs
    
    def create_sinhala_config(self, base_config: ExperimentConfig) -> ExperimentConfig:
        """Create Sinhala-specific configuration"""
        return self.create_experiment_variant(
            base_config,
            {
                "language": "sinhala",
                "enable_translation": True,
                "experiment_id": f"{base_config.experiment_id}_sinhala"
            },
            f"{base_config.experiment_id}_sinhala"
        )
    
    def validate_config(self, config: ExperimentConfig) -> List[str]:
        """Validate configuration parameters"""
        issues = []
        
        # Validate model names
        if not config.embedding_model:
            issues.append("Embedding model not specified")
        
        if not config.llm_model:
            issues.append("LLM model not specified")
        
        # Validate numerical parameters
        if config.llm_temperature < 0 or config.llm_temperature > 1:
            issues.append("LLM temperature must be between 0 and 1")
        
        if config.chunk_size <= 0:
            issues.append("Chunk size must be positive")
        
        if config.chunk_overlap < 0 or config.chunk_overlap >= config.chunk_size:
            issues.append("Chunk overlap must be non-negative and less than chunk size")
        
        if config.max_chunks <= 0:
            issues.append("Max chunks must be positive")
        
        if config.similarity_threshold < 0 or config.similarity_threshold > 1:
            issues.append("Similarity threshold must be between 0 and 1")
        
        # Validate strategy
        valid_strategies = ["semantic", "lexical", "hybrid", "multi_vector", "parent_child"]
        if config.retrieval_strategy not in valid_strategies:
            issues.append(f"Invalid retrieval strategy. Must be one of: {valid_strategies}")
        
        return issues
    
    def get_config_summary(self, config: ExperimentConfig) -> Dict[str, Any]:
        """Get a summary of key configuration parameters"""
        return {
            'experiment_id': config.experiment_id,
            'embedding_model': config.embedding_model.split('/')[-1],
            'llm_model': config.llm_model.split('/')[-1],
            'retrieval_strategy': config.retrieval_strategy,
            'chunk_size': config.chunk_size,
            'language': config.language,
            'validation_enabled': config.enable_quality_validation,
            'reranking_enabled': config.enable_reranking
        }
    
    def list_saved_configs(self) -> List[str]:
        """List all saved experiment configurations"""
        config_files = list((self.config_dir / "experiments").glob("*.json"))
        return [f.stem for f in config_files]
    
    def create_preset_configs(self):
        """Create preset configurations for common scenarios"""
        
        # High Performance Config
        high_perf = self.create_experiment_variant(
            self.default_config,
            {
                "embedding_model": "BAAI/bge-large-en-v1.5",
                "llm_model": "meta-llama/Llama-3.3-70B-Instruct-Turbo-Free",
                "retrieval_strategy": "hybrid",
                "enable_reranking": True,
                "max_chunks": 15,
                "enable_quality_validation": True
            },
            "high_performance"
        )
        
        # Fast Response Config
        fast_response = self.create_experiment_variant(
            self.default_config,
            {
                "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
                "llm_model": "meta-llama/Llama-3.1-8B-Instruct-Turbo",
                "retrieval_strategy": "semantic",
                "enable_reranking": False,
                "max_chunks": 5,
                "enable_quality_validation": False,
                "llm_max_tokens": 256
            },
            "fast_response"
        )
        
        # Multilingual Config
        multilingual = self.create_experiment_variant(
            self.default_config,
            {
                "language": "sinhala",
                "enable_translation": True,
                "embedding_model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                "retrieval_strategy": "hybrid"
            },
            "multilingual"
        )
        
        # Research Config (comprehensive evaluation)
        research = self.create_experiment_variant(
            self.default_config,
            {
                "enable_evaluation": True,
                "evaluation_metrics": ["precision", "recall", "bleu", "rouge", "bertscore", "faithfulness"],
                "enable_quality_validation": True,
                "enable_parallel_processing": False,  # For deterministic evaluation
                "llm_temperature": 0.0  # Deterministic generation
            },
            "research_evaluation"
        )
        
        # Save preset configs
        presets = {
            "high_performance": high_perf,
            "fast_response": fast_response, 
            "multilingual": multilingual,
            "research_evaluation": research
        }
        
        for name, config in presets.items():
            filepath = self.config_dir / "presets" / f"{name}.json"
            with open(filepath, 'w') as f:
                json.dump(asdict(config), f, indent=2)
    
    def load_preset_config(self, preset_name: str) -> ExperimentConfig:
        """Load a preset configuration"""
        filepath = self.config_dir / "presets" / f"{preset_name}.json"
        
        if not filepath.exists():
            raise FileNotFoundError(f"Preset configuration not found: {preset_name}")
        
        with open(filepath, 'r') as f:
            config_dict = json.load(f)
        
        return ExperimentConfig(**config_dict)

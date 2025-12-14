"""
Legacy System Integration
========================

Integrates with the existing SL Tutor system components.
Provides adapters for reusing existing vector stores and models.
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging

# Add existing system paths to import legacy components
ORIGINAL_ENGLISH_PATH = Path(__file__).parent.parent.parent / "Hugging_Face_Deployment" / "sl_tutor"
ORIGINAL_SINHALA_PATH = Path(__file__).parent.parent.parent / "Hugging_Face_Deployment_Sinhala" / "sl_tutor_sinhala"

class LegacySystemIntegration:
    """
    Integration adapter for existing SL Tutor components.
    
    Provides:
    - Access to existing vector stores
    - Integration with existing LLM setup
    - Reuse of existing data processing
    - Backward compatibility
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("LegacyIntegration")
        
        self.english_system_path = ORIGINAL_ENGLISH_PATH
        self.sinhala_system_path = ORIGINAL_SINHALA_PATH
        
        # Add paths to sys.path for imports
        if str(self.english_system_path) not in sys.path:
            sys.path.insert(0, str(self.english_system_path))
        if str(self.sinhala_system_path) not in sys.path:
            sys.path.insert(0, str(self.sinhala_system_path))
        
        self._load_legacy_components()
    
    def _load_legacy_components(self):
        """Load existing system components"""
        
        try:
            # Import existing RAG system
            from utils.build_rag import RAG
            from utils.llm import LLM
            from utils.inference import predict_rag
            
            self.legacy_rag = RAG
            self.legacy_llm = LLM
            self.legacy_inference = predict_rag
            
            self.logger.info("Legacy components loaded successfully")
            
        except ImportError as e:
            self.logger.error(f"Failed to load legacy components: {e}")
            self.legacy_rag = None
            self.legacy_llm = None
            self.legacy_inference = None
    
    def get_existing_vector_store(self, language: str = "english"):
        """Get existing vector store for specified language"""
        
        if not self.legacy_rag:
            raise RuntimeError("Legacy RAG system not available")
        
        try:
            # Switch to appropriate system path
            if language == "sinhala":
                original_path = os.getcwd()
                os.chdir(self.sinhala_system_path)
            else:
                original_path = os.getcwd()
                os.chdir(self.english_system_path)
            
            # Initialize RAG system
            rag_system = self.legacy_rag()
            vector_store = rag_system.load_vector_db()
            
            # Restore original path
            os.chdir(original_path)
            
            self.logger.info(f"Loaded existing {language} vector store")
            return vector_store
            
        except Exception as e:
            self.logger.error(f"Failed to load {language} vector store: {e}")
            # Restore path even on error
            if 'original_path' in locals():
                os.chdir(original_path)
            return None
    
    def get_existing_llm(self, language: str = "english"):
        """Get existing LLM instance for specified language"""
        
        if not self.legacy_llm:
            raise RuntimeError("Legacy LLM system not available")
        
        try:
            # Switch to appropriate system path for environment variables
            if language == "sinhala":
                original_path = os.getcwd()
                os.chdir(self.sinhala_system_path)
            else:
                original_path = os.getcwd()
                os.chdir(self.english_system_path)
            
            # Initialize LLM system
            llm_system = self.legacy_llm()
            llm_instance = llm_system.get_llm_together()  # Use Together AI model
            
            # Restore original path
            os.chdir(original_path)
            
            self.logger.info(f"Loaded existing {language} LLM")
            return llm_instance
            
        except Exception as e:
            self.logger.error(f"Failed to load {language} LLM: {e}")
            # Restore path even on error
            if 'original_path' in locals():
                os.chdir(original_path)
            return None
    
    async def legacy_predict_rag(self, query: str, language: str = "english") -> str:
        """Use legacy predict_rag function for comparison"""
        
        if not self.legacy_inference:
            raise RuntimeError("Legacy inference system not available")
        
        try:
            # Switch to appropriate system path
            if language == "sinhala":
                original_path = os.getcwd()
                os.chdir(self.sinhala_system_path)
            else:
                original_path = os.getcwd()
                os.chdir(self.english_system_path)
            
            # Use legacy inference
            result = self.legacy_inference(query)
            
            # Restore original path
            os.chdir(original_path)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Legacy inference failed: {e}")
            # Restore path even on error
            if 'original_path' in locals():
                os.chdir(original_path)
            raise e
    
    def compare_with_legacy(self, query: str, enhanced_result: str, language: str = "english") -> Dict[str, Any]:
        """Compare enhanced system result with legacy system"""
        
        try:
            # Get legacy result
            legacy_result = asyncio.run(self.legacy_predict_rag(query, language))
            
            # Simple comparison metrics
            comparison = {
                'query': query,
                'language': language,
                'enhanced_answer': enhanced_result,
                'legacy_answer': legacy_result,
                'enhanced_length': len(enhanced_result.split()),
                'legacy_length': len(legacy_result.split()),
                'length_difference': len(enhanced_result.split()) - len(legacy_result.split())
            }
            
            # Calculate simple similarity (placeholder)
            similarity = self._calculate_simple_similarity(enhanced_result, legacy_result)
            comparison['similarity_score'] = similarity
            
            return comparison
            
        except Exception as e:
            self.logger.error(f"Comparison with legacy failed: {e}")
            return {
                'error': str(e),
                'query': query,
                'enhanced_answer': enhanced_result
            }
    
    def _calculate_simple_similarity(self, text1: str, text2: str) -> float:
        """Calculate simple word overlap similarity"""
        
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def migrate_data(self, target_path: str):
        """Migrate data from legacy systems to enhanced system"""
        
        target = Path(target_path)
        target.mkdir(parents=True, exist_ok=True)
        
        # Copy textbook PDFs
        textbook_sources = [
            self.english_system_path / "source_data",
            self.sinhala_system_path / "source_data",
            Path(__file__).parent.parent.parent / "Text_Books"
        ]
        
        textbooks_copied = 0
        for source_dir in textbook_sources:
            if source_dir.exists():
                for pdf_file in source_dir.glob("*.pdf"):
                    target_file = target / pdf_file.name
                    if not target_file.exists():
                        import shutil
                        shutil.copy2(pdf_file, target_file)
                        textbooks_copied += 1
        
        self.logger.info(f"Migrated {textbooks_copied} textbook files to {target}")
        
        return textbooks_copied
    
    def get_system_comparison_report(self) -> Dict[str, Any]:
        """Generate comparison report between legacy and enhanced systems"""
        
        return {
            'legacy_system': {
                'english_path': str(self.english_system_path),
                'sinhala_path': str(self.sinhala_system_path),
                'components_available': {
                    'rag': self.legacy_rag is not None,
                    'llm': self.legacy_llm is not None,
                    'inference': self.legacy_inference is not None
                }
            },
            'enhanced_system': {
                'architecture': 'multi-agent',
                'retrieval_strategies': ['semantic', 'lexical', 'hybrid', 'multi_vector'],
                'new_features': [
                    'source_attribution',
                    'quality_validation', 
                    'advanced_chunking',
                    'comprehensive_evaluation',
                    'experiment_framework'
                ]
            },
            'key_improvements': [
                'Multi-agent architecture for better modularity',
                'Hybrid retrieval for improved accuracy',
                'Source attribution with page numbers',
                'Quality validation for educational appropriateness',
                'Comprehensive evaluation framework for research',
                'A/B testing capabilities for systematic comparison'
            ]
        }

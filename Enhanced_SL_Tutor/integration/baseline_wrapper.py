"""
Baseline System Wrapper
=======================

Wrapper for baseline HuggingFace deployment that handles imports properly.
"""

import os
import sys
from pathlib import Path
from typing import Optional
import logging

# Set up paths
ENGLISH_DEPLOYMENT = Path(__file__).parent.parent.parent / "Hugging_Face_Deployment" / "sl_tutor"
SINHALA_DEPLOYMENT = Path(__file__).parent.parent.parent / "Hugging_Face_Deployment_Sinhala" / "sl_tutor_sinhala"


class BaselineRAGWrapper:
    """Wrapper for baseline RAG system with proper import handling"""
    
    def __init__(self, language: str = "english"):
        self.language = language
        self.logger = logging.getLogger(f"BaselineWrapper_{language}")
        
        # Set deployment path
        if language == "sinhala":
            self.deployment_path = SINHALA_DEPLOYMENT
        else:
            self.deployment_path = ENGLISH_DEPLOYMENT
        
        # Store original directory
        self.original_dir = os.getcwd()
        
        # Initialize components
        self.rag_class = None
        self.llm_class = None
        self.rag_instance = None
        self.llm_instance = None
        
    def initialize(self) -> bool:
        """Initialize the baseline RAG system"""
        
        # Store original sys.path
        original_sys_path = sys.path.copy()
        
        try:
            # Change to deployment directory for proper imports
            os.chdir(self.deployment_path)
            
            # Set up environment variables for the baseline system
            self._setup_environment_variables()
            
            # Temporarily manipulate sys.path to prioritize deployment path
            # while preserving standard library and site-packages
            sys.path.clear()
            sys.path.insert(0, str(self.deployment_path))
            
            # Identify Enhanced_SL_Tutor root path (not its subdirectories)
            enhanced_root = str(Path(__file__).parent.parent)
            
            # Add back standard library and site-packages, but not Enhanced_SL_Tutor root
            for path in original_sys_path:
                # Skip the exact Enhanced_SL_Tutor root path
                if path == enhanced_root:
                    continue
                # Keep everything else (standard lib, site-packages, etc.)
                if path != '':  # Skip empty strings
                    sys.path.append(path)
            
            # Import components
            from utils.build_rag import RAG
            from utils.llm import LLM
            
            self.rag_class = RAG
            self.llm_class = LLM
            
            # Initialize instances
            self.rag_instance = RAG()
            self.llm_instance = LLM()
            
            self.logger.info(f"Initialized baseline {self.language} system")
            
            # Restore sys.path and directory
            sys.path.clear()
            sys.path.extend(original_sys_path)
            os.chdir(self.original_dir)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize baseline system: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            # Make sure we restore sys.path and directory
            sys.path.clear()
            sys.path.extend(original_sys_path)
            os.chdir(self.original_dir)
            return False
    
    def _setup_environment_variables(self):
        """Set up environment variables for baseline system"""
        
        # Set paths relative to deployment directory
        os.environ['SOURCE_DATA'] = str(self.deployment_path / 'source_data')
        os.environ['VECTOR_STORE'] = str(self.deployment_path / 'vectorestore')
        # Use bge-base (768 dims) to match the original vector stores
        os.environ['EMBED_MODEL'] = 'BAAI/bge-base-en-v1.5'
        
        # Get TOGETHER_API_KEY from parent environment or use default
        if 'TOGETHER_API_KEY' not in os.environ:
            # Try to load from Enhanced_SL_Tutor .env
            parent_env = Path(__file__).parent.parent / '.env'
            if parent_env.exists():
                from dotenv import load_dotenv
                load_dotenv(parent_env)
        
        self.logger.info(f"Environment configured for {self.language} baseline system")
    
    def get_retriever(self):
        """Get the retriever from the RAG system"""
        
        if not self.rag_instance:
            raise RuntimeError("RAG system not initialized. Call initialize() first.")
        
        try:
            # Change to deployment directory
            os.chdir(self.deployment_path)
            
            # Get retriever
            retriever = self.rag_instance.get_retriever()
            
            # Return to original directory
            os.chdir(self.original_dir)
            
            return retriever
            
        except Exception as e:
            self.logger.error(f"Failed to get retriever: {e}")
            os.chdir(self.original_dir)
            raise
    
    def get_llm(self):
        """Get the LLM instance"""
        
        if not self.llm_instance:
            raise RuntimeError("LLM system not initialized. Call initialize() first.")
        
        try:
            # Change to deployment directory
            os.chdir(self.deployment_path)
            
            # Get LLM
            llm = self.llm_instance.get_llm_together()
            
            # Return to original directory
            os.chdir(self.original_dir)
            
            return llm
            
        except Exception as e:
            self.logger.error(f"Failed to get LLM: {e}")
            os.chdir(self.original_dir)
            raise
    
    def predict(self, query: str, llm=None, retriever=None) -> str:
        """Generate prediction using the baseline system"""
        
        try:
            # Change to deployment directory
            os.chdir(self.deployment_path)
            
            # Use provided or default components
            if llm is None:
                llm = self.get_llm()
            if retriever is None:
                retriever = self.get_retriever()
            
            # Import inference module
            from utils.inference import predict_rag
            from langchain_core.output_parsers import StrOutputParser
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.runnables import RunnablePassthrough
            
            # Create chain similar to baseline
            template = """Try to answer the question based on the following context:
    {context}

    Question: {question}
    """
            prompt = ChatPromptTemplate.from_template(template)
            
            retrieval_chain = (
                {"context": retriever, "question": RunnablePassthrough()}
                | prompt
                | llm
                | StrOutputParser()
            )
            
            result = retrieval_chain.invoke(query)
            
            # Return to original directory
            os.chdir(self.original_dir)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Prediction failed: {e}")
            os.chdir(self.original_dir)
            raise
    
    def __del__(self):
        """Cleanup: ensure we're back in the original directory"""
        try:
            os.chdir(self.original_dir)
        except:
            pass


def get_baseline_rag(language: str = "english") -> Optional[BaselineRAGWrapper]:
    """
    Factory function to get a baseline RAG wrapper.
    
    Args:
        language: 'english' or 'sinhala'
        
    Returns:
        BaselineRAGWrapper instance or None if initialization fails
    """
    wrapper = BaselineRAGWrapper(language=language)
    
    if wrapper.initialize():
        return wrapper
    else:
        return None


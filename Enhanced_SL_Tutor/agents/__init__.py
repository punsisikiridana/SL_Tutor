"""
Multi-Agent RAG System for Enhanced SL Tutor
============================================

This module contains the multi-agent architecture for the enhanced SL Tutor system.
It includes specialized agents for different aspects of the RAG pipeline:

- QueryProcessorAgent: Analyzes and reformulates user questions
- DocumentRetrieverAgent: Handles multiple retrieval strategies  
- AnswerSynthesizerAgent: Generates contextual responses
- QualityValidatorAgent: Validates answer quality and relevance
- MultiAgentCoordinator: Orchestrates the entire pipeline
"""

from .base_agent import BaseAgent
from .query_processor import QueryProcessorAgent
from .document_retriever import DocumentRetrieverAgent
from .answer_synthesizer import AnswerSynthesizerAgent
from .quality_validator import QualityValidatorAgent
from .coordinator import MultiAgentCoordinator

__all__ = [
    'BaseAgent',
    'QueryProcessorAgent', 
    'DocumentRetrieverAgent',
    'AnswerSynthesizerAgent',
    'QualityValidatorAgent',
    'MultiAgentCoordinator'
]

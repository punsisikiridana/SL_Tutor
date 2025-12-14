"""
Integration Components
=====================

Integration with existing SL Tutor components and external services.
"""

from .legacy_integration import LegacySystemIntegration
from .baseline_wrapper import BaselineRAGWrapper, get_baseline_rag

__all__ = [
    'LegacySystemIntegration',
    'BaselineRAGWrapper',
    'get_baseline_rag'
]

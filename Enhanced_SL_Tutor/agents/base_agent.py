"""
Base Agent Class for Multi-Agent RAG System
==========================================

Provides common functionality and interface for all agents in the system.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging
import time
from dataclasses import dataclass
from enum import Enum

class AgentStatus(Enum):
    """Status of agent execution"""
    IDLE = "idle"
    PROCESSING = "processing"
    COMPLETED = "completed" 
    ERROR = "error"

@dataclass
class AgentResult:
    """Standard result format for agent operations"""
    success: bool
    data: Any
    metadata: Dict[str, Any]
    execution_time: float
    error_message: Optional[str] = None
    confidence_score: Optional[float] = None

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the multi-agent RAG system.
    
    Provides common functionality including:
    - Logging and monitoring
    - Error handling
    - Performance tracking
    - Configuration management
    """
    
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.status = AgentStatus.IDLE
        self.logger = self._setup_logger()
        self.execution_history: List[Dict[str, Any]] = []
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger for the agent"""
        logger = logging.getLogger(f"agent.{self.name}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    @abstractmethod
    async def process(self, input_data: Any, context: Dict[str, Any] = None) -> AgentResult:
        """
        Main processing method that each agent must implement.
        
        Args:
            input_data: The input data to process
            context: Additional context information
            
        Returns:
            AgentResult with processing results
        """
        pass
    
    def _start_execution(self, operation: str):
        """Mark start of execution"""
        self.status = AgentStatus.PROCESSING
        self.logger.info(f"Starting {operation}")
        return time.time()
    
    def _end_execution(self, start_time: float, operation: str, success: bool = True):
        """Mark end of execution"""
        execution_time = time.time() - start_time
        self.status = AgentStatus.COMPLETED if success else AgentStatus.ERROR
        
        # Record execution history
        self.execution_history.append({
            'operation': operation,
            'execution_time': execution_time,
            'success': success,
            'timestamp': time.time()
        })
        
        self.logger.info(f"Completed {operation} in {execution_time:.2f}s")
        self.status = AgentStatus.IDLE
        
        return execution_time
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics for the agent"""
        if not self.execution_history:
            return {'total_executions': 0}
            
        executions = len(self.execution_history)
        avg_time = sum(h['execution_time'] for h in self.execution_history) / executions
        success_rate = sum(1 for h in self.execution_history if h['success']) / executions
        
        return {
            'total_executions': executions,
            'average_execution_time': avg_time,
            'success_rate': success_rate,
            'last_execution': self.execution_history[-1]['timestamp']
        }
    
    def reset_history(self):
        """Clear execution history"""
        self.execution_history.clear()
        self.logger.info("Execution history reset")
        
    def update_config(self, new_config: Dict[str, Any]):
        """Update agent configuration"""
        self.config.update(new_config)
        self.logger.info("Configuration updated")
        
    def health_check(self) -> bool:
        """Basic health check for the agent"""
        try:
            # Override in subclasses for specific health checks
            return self.status != AgentStatus.ERROR
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False

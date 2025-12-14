"""
Enhanced SL Tutor - Main Application
===================================

Main entry point for the enhanced multi-agent RAG system.
Demonstrates the usage of the multi-agent architecture.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents import MultiAgentCoordinator
from config import ConfigManager, ExperimentConfig
from evaluation.metrics import EvaluationMetrics
from utils.logger import setup_logging

async def main():
    """Main application entry point"""
    
    # Setup logging
    setup_logging()
    
    print("🚀 Enhanced SL Tutor - Multi-Agent RAG System")
    print("=" * 50)
    
    # Initialize configuration manager
    config_manager = ConfigManager()
    
    # Create preset configurations if they don't exist
    if not list(config_manager.config_dir.glob("presets/*.json")):
        print("📝 Creating preset configurations...")
        config_manager.create_preset_configs()
        print("✅ Preset configurations created")
    
    # Load default configuration
    config = config_manager.default_config
    print(f"📋 Loaded configuration: {config.experiment_id}")
    
    # Initialize multi-agent coordinator
    print("🤖 Initializing multi-agent system...")
    coordinator = MultiAgentCoordinator(asdict(config))
    print("✅ Multi-agent system initialized")
    
    # Perform health check
    print("🔍 Performing system health check...")
    health_status = await coordinator.health_check()
    print("Health Status:")
    for agent, status in health_status.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {agent}: {'Healthy' if status else 'Error'}")
    
    # Demo queries for testing
    demo_queries = [
        "What is photosynthesis?",
        "Explain the process of cellular respiration",
        "What are the different types of chemical bonds?",
        "How does the heart function?",
        "Define Newton's laws of motion"
    ]
    
    print("\n🧪 Running demo queries...")
    print("-" * 30)
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\n{i}. Query: {query}")
        
        try:
            # Process the query through the multi-agent system
            result = await coordinator.process(query, {})
            
            if result.success:
                coordination_result = result.data
                print(f"   ✅ Success (confidence: {coordination_result.confidence_score:.2f})")
                print(f"   📊 Processing time: {coordination_result.total_processing_time:.2f}s")
                print(f"   📚 Sources used: {len(coordination_result.sources)}")
                print(f"   ✔️ Validation passed: {coordination_result.validation_passed}")
                
                # Show first 150 chars of answer
                answer_preview = coordination_result.final_answer[:150]
                if len(coordination_result.final_answer) > 150:
                    answer_preview += "..."
                print(f"   💬 Answer: {answer_preview}")
                
                # Show source information
                if coordination_result.sources:
                    print("   📖 Sources:")
                    for source in coordination_result.sources[:3]:  # Show first 3 sources
                        page = source.get('page_number', 'N/A')
                        section = source.get('section', 'N/A')
                        print(f"      - Page {page}, Section: {section}")
                
            else:
                print(f"   ❌ Failed: {result.error_message}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Show performance statistics
    print("\n📊 System Performance Statistics")
    print("-" * 35)
    
    performance = coordinator.get_pipeline_performance()
    for agent_name, stats in performance.items():
        if stats.get('total_executions', 0) > 0:
            print(f"🤖 {agent_name}:")
            print(f"   Executions: {stats['total_executions']}")
            print(f"   Avg time: {stats['average_execution_time']:.2f}s")
            print(f"   Success rate: {stats['success_rate']:.1%}")
    
    print("\n🎯 System ready for experiments and evaluation!")
    print("Next steps:")
    print("1. Run evaluation suite: python -m evaluation.run_evaluation")
    print("2. Start experiments: python -m experiments.experiment_runner")
    print("3. Launch web interface: python app.py")

def asdict(obj) -> Dict[str, Any]:
    """Convert dataclass to dictionary"""
    if hasattr(obj, '__dataclass_fields__'):
        return {k: getattr(obj, k) for k in obj.__dataclass_fields__.keys()}
    return obj.__dict__

if __name__ == "__main__":
    asyncio.run(main())

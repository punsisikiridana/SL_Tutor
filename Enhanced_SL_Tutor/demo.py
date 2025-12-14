"""
Enhanced SL Tutor - Demonstration Script
========================================

Demonstrates the capabilities of the multi-agent RAG system.
Shows comparisons between different configurations and approaches.
"""

import asyncio
import time
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents import MultiAgentCoordinator
from config import ConfigManager
from integration.legacy_integration import LegacySystemIntegration
from utils.logger import setup_logging

def print_header(title: str):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"🎓 {title}")
    print(f"{'='*60}")

def print_section(title: str):
    """Print formatted section"""
    print(f"\n{'-'*40}")
    print(f"📋 {title}")
    print(f"{'-'*40}")

async def demo_multi_agent_system():
    """Demonstrate the multi-agent system capabilities"""
    
    print_header("Enhanced SL Tutor - Multi-Agent RAG Demo")
    
    # Setup logging
    setup_logging(log_level="INFO")
    
    print_section("System Initialization")
    
    # Initialize configuration manager
    config_manager = ConfigManager()
    print("✅ Configuration manager initialized")
    
    # Create preset configurations
    config_manager.create_preset_configs()
    print("✅ Preset configurations created")
    
    # Load high-performance configuration
    try:
        config = config_manager.load_preset_config("high_performance")
        print(f"✅ Loaded configuration: {config.experiment_id}")
    except:
        config = config_manager.default_config
        print("✅ Using default configuration")
    
    # Convert config to dict for coordinator
    def asdict(obj):
        if hasattr(obj, '__dataclass_fields__'):
            return {k: getattr(obj, k) for k in obj.__dataclass_fields__.keys()}
        return obj.__dict__
    
    config_dict = asdict(config)
    
    # Initialize multi-agent coordinator
    coordinator = MultiAgentCoordinator({
        'agent_configs': {
            'query_processor': {},
            'document_retriever': {
                'default_strategy': config_dict.get('retrieval_strategy', 'hybrid'),
                'max_chunks': config_dict.get('max_chunks', 10),
                'enable_reranking': config_dict.get('enable_reranking', True)
            },
            'answer_synthesizer': {
                'include_citations': True,
                'citation_format': config_dict.get('citation_format', 'numbered'),
                'answer_style': config_dict.get('answer_style', 'educational')
            },
            'quality_validator': {
                'quality_threshold': 0.7,
                'enable_hallucination_detection': True
            }
        },
        'enable_quality_validation': config_dict.get('enable_quality_validation', True),
        'enable_parallel_processing': config_dict.get('enable_parallel_processing', True),
        'timeout_seconds': config_dict.get('timeout_seconds', 30)
    })
    print("✅ Multi-agent coordinator initialized")
    
    # Perform health check
    print_section("System Health Check")
    health_status = await coordinator.health_check()
    for agent, status in health_status.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {agent.replace('_', ' ').title()}: {'Healthy' if status else 'Error'}")
    
    print_section("Demo Queries Processing")
    
    # Test queries covering different types
    demo_queries = [
        {
            "query": "What is photosynthesis?",
            "type": "Definition",
            "expected_intent": "definition"
        },
        {
            "query": "Explain the process of cellular respiration", 
            "type": "Explanation",
            "expected_intent": "explanation"
        },
        {
            "query": "What are the differences between mitosis and meiosis?",
            "type": "Comparison", 
            "expected_intent": "comparison"
        },
        {
            "query": "How do you calculate the speed of an object?",
            "type": "Calculation",
            "expected_intent": "calculation"
        },
        {
            "query": "List the types of chemical bonds",
            "type": "Listing",
            "expected_intent": "listing"
        }
    ]
    
    total_processing_time = 0
    successful_queries = 0
    
    for i, query_info in enumerate(demo_queries, 1):
        query = query_info["query"]
        query_type = query_info["type"]
        
        print(f"\n🔬 Query {i}: {query}")
        print(f"   Type: {query_type}")
        
        start_time = time.time()
        
        try:
            # Process query through multi-agent system
            result = await coordinator.process(query, {'language': 'english'})
            
            processing_time = time.time() - start_time
            total_processing_time += processing_time
            
            if result.success:
                successful_queries += 1
                coordination_result = result.data
                
                print(f"   ✅ Success!")
                print(f"   ⏱️  Processing Time: {coordination_result.total_processing_time:.2f}s")
                print(f"   🎯 Confidence: {coordination_result.confidence_score:.2f}")
                print(f"   ✔️  Validation: {'Passed' if coordination_result.validation_passed else 'Failed'}")
                print(f"   📚 Sources: {len(coordination_result.sources)} documents")
                
                # Show answer preview
                answer_preview = coordination_result.final_answer[:200]
                if len(coordination_result.final_answer) > 200:
                    answer_preview += "..."
                print(f"   💬 Answer Preview: {answer_preview}")
                
                # Show sources
                if coordination_result.sources:
                    print("   📖 Source Details:")
                    for j, source in enumerate(coordination_result.sources[:3], 1):
                        page = source.get('page_number', 'N/A')
                        section = source.get('section', 'N/A')
                        confidence = source.get('confidence', 0.0)
                        print(f"      {j}. Page {page}, {section} (confidence: {confidence:.2f})")
                
            else:
                print(f"   ❌ Failed: {result.error_message}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print_section("Performance Summary")
    print(f"📊 Queries Processed: {len(demo_queries)}")
    print(f"✅ Successful Queries: {successful_queries}")
    print(f"📈 Success Rate: {successful_queries/len(demo_queries)*100:.1f}%")
    print(f"⏱️  Average Processing Time: {total_processing_time/len(demo_queries):.2f}s")
    
    # Get detailed performance statistics
    performance = coordinator.get_pipeline_performance()
    print(f"\n🤖 Agent Performance:")
    for agent_name, stats in performance.items():
        if stats.get('total_executions', 0) > 0:
            print(f"   {agent_name.replace('_', ' ').title()}:")
            print(f"     Executions: {stats['total_executions']}")
            print(f"     Avg Time: {stats['average_execution_time']:.2f}s")
            print(f"     Success Rate: {stats['success_rate']:.1%}")
    
    return coordinator

async def demo_configuration_variants():
    """Demonstrate different configuration variants"""
    
    print_header("Configuration Variants Demonstration")
    
    config_manager = ConfigManager()
    
    # Generate different configurations
    base_config = config_manager.default_config
    
    print_section("Available Configurations")
    
    # Show preset configurations
    presets = ["high_performance", "fast_response", "multilingual", "research_evaluation"]
    for preset in presets:
        try:
            preset_config = config_manager.load_preset_config(preset)
            summary = config_manager.get_config_summary(preset_config)
            
            print(f"📋 {preset.replace('_', ' ').title()}:")
            print(f"   Embedding: {summary['embedding_model']}")
            print(f"   LLM: {summary['llm_model']}")
            print(f"   Strategy: {summary['retrieval_strategy']}")
            print(f"   Validation: {'Enabled' if summary['validation_enabled'] else 'Disabled'}")
            print(f"   Reranking: {'Enabled' if summary['reranking_enabled'] else 'Disabled'}")
            
        except Exception as e:
            print(f"❌ Failed to load {preset}: {e}")
    
    print_section("Ablation Study Configurations")
    
    # Generate ablation study configs
    ablation_configs = config_manager.generate_ablation_configs(base_config)
    print(f"Generated {len(ablation_configs)} ablation study configurations:")
    
    # Group by type
    config_types = {}
    for config in ablation_configs:
        config_type = config.experiment_id.split('_')[0]
        if config_type not in config_types:
            config_types[config_type] = []
        config_types[config_type].append(config)
    
    for config_type, configs in config_types.items():
        print(f"   📊 {config_type.title()} variants: {len(configs)}")
        for config in configs[:3]:  # Show first 3 examples
            print(f"     - {config.experiment_id}")

async def demo_legacy_integration():
    """Demonstrate integration with legacy system"""
    
    print_header("Legacy System Integration Demo")
    
    # Initialize legacy integration
    legacy_integration = LegacySystemIntegration({})
    
    print_section("Legacy System Status")
    
    # Get comparison report
    comparison_report = legacy_integration.get_system_comparison_report()
    
    legacy_info = comparison_report['legacy_system']
    print("🔗 Legacy System Components:")
    for component, available in legacy_info['components_available'].items():
        status_icon = "✅" if available else "❌"
        print(f"   {status_icon} {component.upper()}: {'Available' if available else 'Not Available'}")
    
    enhanced_info = comparison_report['enhanced_system']
    print(f"\n🚀 Enhanced System:")
    print(f"   Architecture: {enhanced_info['architecture']}")
    print(f"   Retrieval Strategies: {', '.join(enhanced_info['retrieval_strategies'])}")
    
    print("\n✨ Key Improvements:")
    for improvement in comparison_report['key_improvements']:
        print(f"   • {improvement}")
    
    print_section("Data Migration")
    
    # Demonstrate data migration
    data_dir = Path("./data/textbooks")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        migrated_files = legacy_integration.migrate_data(str(data_dir))
        print(f"📁 Migrated {migrated_files} textbook files from legacy systems")
    except Exception as e:
        print(f"❌ Migration failed: {e}")

async def main():
    """Main demonstration function"""
    
    print("🚀 Starting Enhanced SL Tutor Demonstration")
    print("This demo showcases the multi-agent RAG system capabilities")
    
    # Demo 1: Multi-agent system
    coordinator = await demo_multi_agent_system()
    
    # Demo 2: Configuration variants  
    await demo_configuration_variants()
    
    # Demo 3: Legacy integration
    await demo_legacy_integration()
    
    print_header("Next Steps for Research")
    
    print("""
🔬 Research Implementation Plan:

Phase 1 ✅ COMPLETED:
• Multi-agent architecture implemented
• Configuration management system
• Basic evaluation framework
• Legacy system integration

Phase 2 🔄 NEXT STEPS:
• Connect to existing vector stores
• Implement actual retrieval methods
• Add reranking with cross-encoder models
• Create evaluation datasets from textbooks

Phase 3 📊 EVALUATION:
• Run systematic experiments comparing:
  - Different embedding models (BGE, E5, MiniLM)
  - Retrieval strategies (semantic, lexical, hybrid)
  - Chunk sizes and overlap settings
  - LLM models and parameters
  - Translation quality (English vs Sinhala)

Phase 4 📝 THESIS WORK:
• Generate comprehensive evaluation results
• Create comparison tables and visualizations
• Document findings and insights
• Prepare research publication materials

🛠️ To continue development:
1. Install dependencies: pip install -r requirements.txt
2. Set up environment: cp env_example.txt .env (and fill in values)
3. Run integration tests: python demo.py
4. Start web interface: python app.py
5. Run experiments: python -m experiments.experiment_runner

📊 The system is designed for systematic experimentation and provides
   all the components needed for comprehensive research evaluation.
    """)

if __name__ == "__main__":
    asyncio.run(main())

"""
Enhanced SL Tutor Web Application
=================================

FastAPI + Gradio web interface for the enhanced multi-agent RAG system.
"""

import asyncio
import os
from typing import Dict, Any, Optional
import gradio as gr
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging

# Import the multi-agent system
from agents import MultiAgentCoordinator
from config import ConfigManager
from utils.logger import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger("EnhancedSLTutor")

# Initialize FastAPI app
app = FastAPI(title="Enhanced SL Tutor API", version="2.0.0")

# Global coordinator instance
coordinator: Optional[MultiAgentCoordinator] = None
config_manager: Optional[ConfigManager] = None

# Request/Response models
class QueryRequest(BaseModel):
    query: str
    language: str = "english"
    config_override: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    answer: str
    confidence_score: float
    sources: List[Dict[str, Any]]
    processing_time: float
    validation_passed: bool

# Initialize system
async def initialize_system():
    """Initialize the multi-agent system"""
    global coordinator, config_manager
    
    logger.info("Initializing Enhanced SL Tutor system...")
    
    # Initialize configuration manager
    config_manager = ConfigManager()
    
    # Load default configuration
    config = config_manager.default_config
    logger.info(f"Loaded configuration: {config.experiment_id}")
    
    # Initialize coordinator
    coordinator = MultiAgentCoordinator({
        'agent_configs': {
            'query_processor': {},
            'document_retriever': {'default_strategy': 'hybrid'},
            'answer_synthesizer': {'include_citations': True},
            'quality_validator': {'quality_threshold': 0.7}
        },
        'enable_quality_validation': True,
        'enable_parallel_processing': True,
        'timeout_seconds': 30
    })
    
    logger.info("Enhanced SL Tutor system initialized successfully")

# FastAPI endpoints
@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a query through the multi-agent system"""
    
    if coordinator is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    try:
        # Prepare context
        context = {
            'language': request.language
        }
        
        # Add config overrides if provided
        if request.config_override:
            context.update(request.config_override)
        
        # Process query
        result = await coordinator.process(request.query, context)
        
        if result.success:
            coordination_result = result.data
            
            return QueryResponse(
                answer=coordination_result.final_answer,
                confidence_score=coordination_result.confidence_score,
                sources=coordination_result.sources,
                processing_time=coordination_result.total_processing_time,
                validation_passed=coordination_result.validation_passed
            )
        else:
            raise HTTPException(status_code=500, detail=f"Query processing failed: {result.error_message}")
    
    except Exception as e:
        logger.error(f"Query processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """System health check endpoint"""
    
    if coordinator is None:
        return {"status": "not_initialized"}
    
    try:
        health_status = await coordinator.health_check()
        overall_health = all(health_status.values())
        
        return {
            "status": "healthy" if overall_health else "degraded",
            "agents": health_status,
            "timestamp": asyncio.get_event_loop().time()
        }
    
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.get("/performance")
async def get_performance_stats():
    """Get system performance statistics"""
    
    if coordinator is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    return coordinator.get_pipeline_performance()

# Gradio interface
async def gradio_interface(query: str, language: str = "English") -> Tuple[str, str, str]:
    """Gradio interface function"""
    
    if coordinator is None:
        return "System not initialized", "0.00", "No sources available"
    
    try:
        # Convert language to lowercase
        lang_code = "english" if language.lower() == "english" else "sinhala"
        
        # Process query
        result = await coordinator.process(query, {'language': lang_code})
        
        if result.success:
            coordination_result = result.data
            
            # Format sources for display
            sources_text = "📚 Sources:\n"
            for source in coordination_result.sources[:5]:  # Show top 5 sources
                page = source.get('page_number', 'N/A')
                section = source.get('section', 'N/A')
                textbook = source.get('textbook', 'Science Grade 11')
                confidence = source.get('confidence', 0.0)
                sources_text += f"• {textbook} - Page {page}, {section} (confidence: {confidence:.2f})\n"
            
            return (
                coordination_result.final_answer,
                f"Confidence: {coordination_result.confidence_score:.2f}\nProcessing Time: {coordination_result.total_processing_time:.2f}s\nValidation: {'✅ Passed' if coordination_result.validation_passed else '❌ Failed'}",
                sources_text
            )
        else:
            return f"Error: {result.error_message}", "0.00", "No sources available"
    
    except Exception as e:
        logger.error(f"Gradio interface error: {e}")
        return f"Error: {str(e)}", "0.00", "No sources available"

# Create Gradio interface
def create_gradio_app():
    """Create Gradio web interface"""
    
    with gr.Blocks(title="Enhanced SL Tutor", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🎓 Enhanced SL Tutor - Multi-Agent RAG System")
        gr.Markdown("Advanced AI tutor for Grade 11 Science with multi-agent architecture")
        
        with gr.Row():
            with gr.Column(scale=2):
                query_input = gr.Textbox(
                    label="Ask your science question",
                    placeholder="e.g., What is photosynthesis? How does cellular respiration work?",
                    lines=2
                )
                
                language_dropdown = gr.Dropdown(
                    choices=["English", "Sinhala"],
                    value="English",
                    label="Language"
                )
                
                submit_btn = gr.Button("Get Answer", variant="primary")
            
            with gr.Column(scale=3):
                answer_output = gr.Textbox(
                    label="Answer",
                    lines=8,
                    interactive=False
                )
                
                info_output = gr.Textbox(
                    label="Processing Information", 
                    lines=3,
                    interactive=False
                )
                
                sources_output = gr.Textbox(
                    label="Sources & References",
                    lines=6,
                    interactive=False
                )
        
        # Example queries
        gr.Markdown("### 📝 Example Questions")
        
        examples = [
            ["What is photosynthesis?", "English"],
            ["Explain the process of cellular respiration", "English"],
            ["What are the different types of chemical bonds?", "English"],
            ["How does the heart function?", "English"],
            ["Define Newton's laws of motion", "English"]
        ]
        
        gr.Examples(
            examples=examples,
            inputs=[query_input, language_dropdown],
            outputs=[answer_output, info_output, sources_output],
            fn=gradio_interface,
            cache_examples=False
        )
        
        # Connect submit button
        submit_btn.click(
            fn=gradio_interface,
            inputs=[query_input, language_dropdown],
            outputs=[answer_output, info_output, sources_output]
        )
        
        gr.Markdown("""
        ### 🔬 Research Features
        
        This enhanced system includes:
        - **Multi-Agent Architecture**: Specialized agents for different RAG components
        - **Advanced Retrieval**: Hybrid semantic + lexical retrieval with reranking
        - **Source Attribution**: Detailed page numbers and section references
        - **Quality Validation**: Automated answer quality assessment
        - **Comprehensive Evaluation**: Multiple metrics for research analysis
        
        Perfect for Masters research in Data Science and AI!
        """)
    
    return demo

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    await initialize_system()

# Main execution
if __name__ == "__main__":
    # Initialize system
    asyncio.run(initialize_system())
    
    # Create and launch Gradio interface
    demo = create_gradio_app()
    
    # Launch the interface
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )

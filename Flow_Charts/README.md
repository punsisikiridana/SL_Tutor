# SL AI Tutor - Flow Charts

This directory contains comprehensive flow charts for the SL AI Tutor system, created using draw.io (diagrams.net).

## Flow Chart Files

### 1. **English_Implementation_Flow.drawio**
- **Purpose**: Detailed flow chart showing the English-only implementation
- **Focus**: Direct processing without translation layers
- **Key Features**: 
  - User input → Gradio → FastAPI → RAG → LLM → Response
  - No translation overhead
  - Optimized for English-speaking users

### 2. **Sinhala_Implementation_Flow.drawio**
- **Purpose**: Detailed flow chart showing the Sinhala-enabled implementation
- **Focus**: Full bilingual support with translation pipeline
- **Key Features**:
  - Sinhala input → Translation → English processing → Translation → Sinhala output
  - Complete translation bridge
  - Designed for Sri Lankan students

### 3. **System_Architecture_Comparison.drawio**
- **Purpose**: Side-by-side comparison of both implementations
- **Focus**: Architecture differences and shared components
- **Key Features**:
  - Visual comparison of both approaches
  - Shared infrastructure components
  - Performance and feature differences

## How to Use These Flow Charts

### Opening in draw.io
1. **Online**: Go to [diagrams.net](https://app.diagrams.net/)
2. **Upload**: Click "Open from" → "Device" → Select the .drawio file
3. **Edit**: Make modifications as needed
4. **Export**: Save as PNG, SVG, PDF, or other formats

### Opening in VS Code
1. **Extension**: Install "Draw.io Integration" extension
2. **Open**: Right-click on .drawio file → "Open With" → "Draw.io Integration"
3. **Edit**: Make changes directly in VS Code
4. **Save**: Changes are automatically saved

### Opening in Desktop App
1. **Download**: Get draw.io desktop app from [diagrams.net](https://diagrams.net/)
2. **Open**: File → Open → Select the .drawio file
3. **Edit**: Full-featured editing experience
4. **Export**: Multiple export options available

## Flow Chart Components

### Color Coding
- **Green**: User input/output and source documents
- **Blue**: Frontend and translation components
- **Yellow**: API and translation layers
- **Purple**: Inference engine and framework components
- **Red**: LLM services
- **Orange**: RAG pipeline components
- **Gray**: Vector storage and infrastructure

### Component Types
- **Rectangles**: Main system components
- **Arrows**: Data flow and process direction
- **Labels**: Process descriptions and data types
- **Boxes**: Information sections and comparisons

## System Architecture Overview

### Shared Components
Both implementations share the same core infrastructure:
- **LLM Service**: Together AI (Llama-3.3-70B)
- **RAG Pipeline**: Document processing and retrieval
- **Vector Database**: ChromaDB with BGE embeddings
- **Source Documents**: Grade 11 Science curriculum PDFs
- **Framework Stack**: LangChain, FastAPI, Gradio, ChromaDB

### Key Differences
| Aspect | English Implementation | Sinhala Implementation |
|--------|----------------------|----------------------|
| **Language Support** | English only | Sinhala ↔ English |
| **Translation** | None | Google Translator API |
| **Response Time** | Faster | Slower (translation overhead) |
| **Examples** | 5 questions | 18 science examples |
| **Gradio Version** | Standard | 4.8.0 specific |
| **User Base** | International students | Sri Lankan students |

## Use Cases

### English Implementation
- International students studying Sri Lankan curriculum
- English-medium schools
- Research and development purposes
- Performance-critical applications

### Sinhala Implementation
- Sri Lankan students (primary target)
- Sinhala-medium schools
- Localized education initiatives
- Bilingual learning environments

## Technical Specifications

### Performance Characteristics
- **Response Time**: Real-time processing
- **Memory Usage**: Efficient vector storage
- **Scalability**: Cloud LLM + local vector database
- **Accuracy**: Context-grounded responses
- **Chunk Size**: 500 tokens per document chunk
- **Overlap**: 0 tokens (no overlap between chunks)

### Technology Stack
- **Frontend**: Gradio (chat interface)
- **Backend**: FastAPI (REST API)
- **LLM**: Together AI (cloud-based)
- **Vector DB**: ChromaDB (local storage)
- **Embeddings**: BGE (HuggingFace)
- **Framework**: LangChain (RAG orchestration)
- **Translation**: deep_translator (Sinhala only)

## Maintenance and Updates

### Updating Flow Charts
1. **Modify**: Edit the .drawio files as needed
2. **Version Control**: Commit changes to git
3. **Documentation**: Update this README if needed
4. **Export**: Generate static images for documentation

### Best Practices
- Keep flow charts synchronized with code changes
- Use consistent color coding and naming conventions
- Include version information in chart titles
- Export to multiple formats for different use cases

## Support and Questions

For questions about these flow charts or the SL AI Tutor system:
- Review the main project documentation
- Check the implementation code in the respective directories
- Refer to the technical specifications above

---

**Note**: These flow charts are living documents that should be updated as the system evolves. Always ensure they reflect the current implementation state. 
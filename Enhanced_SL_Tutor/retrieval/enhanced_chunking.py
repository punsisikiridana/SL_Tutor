"""
Enhanced Chunking Strategies
===========================

Advanced text chunking methods for better retrieval and context preservation.
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from langchain.text_splitter import RecursiveCharacterTextSplitter, TokenTextSplitter
from langchain.docstore.document import Document

@dataclass
class ChunkMetadata:
    """Enhanced metadata for document chunks"""
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    subsection_title: Optional[str] = None
    textbook_name: Optional[str] = None
    chapter: Optional[str] = None
    start_index: Optional[int] = None
    end_index: Optional[int] = None
    chunk_type: Optional[str] = None  # 'paragraph', 'section', 'formula', etc.
    importance_score: Optional[float] = None

class EnhancedChunking:
    """
    Enhanced chunking strategies for better document processing.
    
    Strategies:
    - Semantic chunking based on content structure
    - Adaptive chunking with variable sizes
    - Hierarchical chunking (parent-child relationships)
    - Content-aware chunking (formulas, tables, diagrams)
    - Overlap optimization for context preservation
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.chunk_size = config.get('chunk_size', 500)
        self.chunk_overlap = config.get('chunk_overlap', 50)
        self.min_chunk_size = config.get('min_chunk_size', 100)
        self.max_chunk_size = config.get('max_chunk_size', 1000)
        
        # Initialize text splitters
        self._initialize_splitters()
        
        # Pattern matching for structure detection
        self._initialize_patterns()
    
    def _initialize_splitters(self):
        """Initialize various text splitters"""
        
        self.recursive_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            add_start_index=True,
            strip_whitespace=True,
            separators=["\n\n", "\n", ".", " ", ""]
        )
        
        self.token_splitter = TokenTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap
        )
        
        self.semantic_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size * 2,  # Larger chunks for semantic coherence
            chunk_overlap=self.chunk_overlap * 2,
            separators=["\n\n\n", "\n\n", "\n", ".", "!", "?", " ", ""]
        )
    
    def _initialize_patterns(self):
        """Initialize patterns for structure detection"""
        
        self.section_patterns = [
            r'^Chapter\s+\d+',
            r'^\d+\.\s+[A-Z][^.]*$',
            r'^[A-Z][^.]*:$',
            r'^\*\*[^*]+\*\*$'  # Bold section headers
        ]
        
        self.formula_patterns = [
            r'[A-Za-z]+\s*=\s*[^.]+',  # Basic equations
            r'\$[^$]+\$',  # LaTeX math
            r'\\[^\\]+\\',  # LaTeX blocks
        ]
        
        self.list_patterns = [
            r'^\s*\d+\.\s+',  # Numbered lists
            r'^\s*[a-z]\)\s+',  # Lettered lists  
            r'^\s*[-*]\s+',  # Bullet points
        ]
    
    def chunk_documents(self, documents: List[Document], strategy: str = "adaptive") -> List[Document]:
        """
        Main method to chunk documents using specified strategy.
        
        Args:
            documents: List of documents to chunk
            strategy: Chunking strategy to use
            
        Returns:
            List of chunked documents with enhanced metadata
        """
        
        if strategy == "adaptive":
            return self._adaptive_chunking(documents)
        elif strategy == "semantic":
            return self._semantic_chunking(documents)
        elif strategy == "hierarchical":
            return self._hierarchical_chunking(documents)
        elif strategy == "content_aware":
            return self._content_aware_chunking(documents)
        else:
            # Default to enhanced recursive chunking
            return self._enhanced_recursive_chunking(documents)
    
    def _adaptive_chunking(self, documents: List[Document]) -> List[Document]:
        """Adaptive chunking with variable sizes based on content"""
        
        chunked_docs = []
        
        for doc in documents:
            content = doc.page_content
            metadata = doc.metadata
            
            # Analyze content structure
            structure_info = self._analyze_content_structure(content)
            
            # Determine optimal chunk size based on structure
            optimal_size = self._calculate_optimal_chunk_size(structure_info)
            
            # Create adaptive splitter
            adaptive_splitter = RecursiveCharacterTextSplitter(
                chunk_size=optimal_size,
                chunk_overlap=max(20, optimal_size // 10),
                add_start_index=True,
                strip_whitespace=True
            )
            
            # Split and enhance metadata
            chunks = adaptive_splitter.split_documents([doc])
            
            for i, chunk in enumerate(chunks):
                enhanced_metadata = self._enhance_chunk_metadata(
                    chunk, metadata, structure_info, i
                )
                chunk.metadata.update(enhanced_metadata)
                chunked_docs.append(chunk)
        
        return chunked_docs
    
    def _semantic_chunking(self, documents: List[Document]) -> List[Document]:
        """Semantic chunking that preserves meaning boundaries"""
        
        chunked_docs = []
        
        for doc in documents:
            # Split by semantic boundaries (paragraphs, sections)
            semantic_chunks = self._split_by_semantic_boundaries(doc.page_content)
            
            for i, chunk_text in enumerate(semantic_chunks):
                if len(chunk_text.strip()) < self.min_chunk_size:
                    continue  # Skip very small chunks
                
                # Create chunk with enhanced metadata
                chunk = Document(
                    page_content=chunk_text,
                    metadata={
                        **doc.metadata,
                        'chunk_index': i,
                        'chunk_type': 'semantic',
                        'semantic_unit': self._identify_semantic_unit(chunk_text)
                    }
                )
                
                chunked_docs.append(chunk)
        
        return chunked_docs
    
    def _hierarchical_chunking(self, documents: List[Document]) -> List[Document]:
        """Hierarchical chunking with parent-child relationships"""
        
        chunked_docs = []
        
        for doc in documents:
            # Create hierarchical chunks at different levels
            parent_chunks = self._create_parent_chunks(doc)
            
            for parent_chunk in parent_chunks:
                # Create child chunks within each parent
                child_chunks = self._create_child_chunks(parent_chunk)
                
                # Add parent chunk
                chunked_docs.append(parent_chunk)
                
                # Add child chunks with parent reference
                for child in child_chunks:
                    child.metadata['parent_id'] = id(parent_chunk)
                    chunked_docs.append(child)
        
        return chunked_docs
    
    def _content_aware_chunking(self, documents: List[Document]) -> List[Document]:
        """Content-aware chunking that handles different content types"""
        
        chunked_docs = []
        
        for doc in documents:
            content = doc.page_content
            
            # Identify different content types in the document
            content_segments = self._segment_by_content_type(content)
            
            for segment in content_segments:
                # Apply appropriate chunking strategy based on content type
                if segment['type'] == 'formula':
                    chunks = self._chunk_formulas(segment['content'])
                elif segment['type'] == 'table':
                    chunks = self._chunk_tables(segment['content'])
                elif segment['type'] == 'list':
                    chunks = self._chunk_lists(segment['content'])
                else:
                    chunks = self._chunk_regular_text(segment['content'])
                
                # Create documents with type-specific metadata
                for chunk_text in chunks:
                    chunk = Document(
                        page_content=chunk_text,
                        metadata={
                            **doc.metadata,
                            'content_type': segment['type'],
                            'chunk_method': 'content_aware'
                        }
                    )
                    chunked_docs.append(chunk)
        
        return chunked_docs
    
    def _enhanced_recursive_chunking(self, documents: List[Document]) -> List[Document]:
        """Enhanced version of recursive chunking with better metadata"""
        
        chunks = self.recursive_splitter.split_documents(documents)
        
        # Enhance each chunk with additional metadata
        enhanced_chunks = []
        for chunk in chunks:
            enhanced_metadata = self._enhance_chunk_metadata(chunk, chunk.metadata, {}, 0)
            chunk.metadata.update(enhanced_metadata)
            enhanced_chunks.append(chunk)
        
        return enhanced_chunks
    
    def _analyze_content_structure(self, content: str) -> Dict[str, Any]:
        """Analyze the structure of content to determine optimal chunking"""
        
        structure_info = {
            'paragraph_count': len(re.findall(r'\n\n+', content)),
            'sentence_count': len(re.findall(r'[.!?]+', content)),
            'has_sections': bool(re.search(r'|'.join(self.section_patterns), content, re.MULTILINE)),
            'has_formulas': bool(re.search(r'|'.join(self.formula_patterns), content)),
            'has_lists': bool(re.search(r'|'.join(self.list_patterns), content, re.MULTILINE)),
            'average_sentence_length': len(content.split()) / max(1, len(re.findall(r'[.!?]+', content)))
        }
        
        return structure_info
    
    def _calculate_optimal_chunk_size(self, structure_info: Dict[str, Any]) -> int:
        """Calculate optimal chunk size based on content structure"""
        
        base_size = self.chunk_size
        
        # Adjust based on structure
        if structure_info['has_sections']:
            base_size = int(base_size * 1.2)  # Larger chunks for sectioned content
        
        if structure_info['has_formulas']:
            base_size = int(base_size * 0.8)  # Smaller chunks for formula-heavy content
        
        if structure_info['average_sentence_length'] > 20:
            base_size = int(base_size * 1.1)  # Larger chunks for complex sentences
        
        # Ensure within bounds
        return max(self.min_chunk_size, min(self.max_chunk_size, base_size))
    
    def _enhance_chunk_metadata(self, chunk: Document, original_metadata: Dict[str, Any], 
                               structure_info: Dict[str, Any], chunk_index: int) -> Dict[str, Any]:
        """Enhance chunk metadata with additional information"""
        
        enhanced = {
            'chunk_index': chunk_index,
            'chunk_length': len(chunk.page_content),
            'word_count': len(chunk.page_content.split()),
            'structure_info': structure_info
        }
        
        # Extract section information if available
        section_info = self._extract_section_info(chunk.page_content)
        if section_info:
            enhanced.update(section_info)
        
        # Calculate importance score
        enhanced['importance_score'] = self._calculate_chunk_importance(chunk.page_content)
        
        return enhanced
    
    def _split_by_semantic_boundaries(self, content: str) -> List[str]:
        """Split content by semantic boundaries"""
        
        # Split by double newlines (paragraph boundaries)
        paragraphs = re.split(r'\n\n+', content)
        
        semantic_chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # Check if adding this paragraph would exceed chunk size
            test_chunk = current_chunk + "\n\n" + paragraph if current_chunk else paragraph
            
            if len(test_chunk.split()) > self.chunk_size and current_chunk:
                # Save current chunk and start new one
                semantic_chunks.append(current_chunk.strip())
                current_chunk = paragraph
            else:
                current_chunk = test_chunk
        
        # Add final chunk
        if current_chunk.strip():
            semantic_chunks.append(current_chunk.strip())
        
        return semantic_chunks
    
    def _identify_semantic_unit(self, text: str) -> str:
        """Identify the type of semantic unit"""
        
        if re.search(r'|'.join(self.section_patterns), text, re.MULTILINE):
            return 'section_header'
        elif re.search(r'|'.join(self.formula_patterns), text):
            return 'formula_content'
        elif re.search(r'|'.join(self.list_patterns), text, re.MULTILINE):
            return 'list_content'
        elif len(re.findall(r'[.!?]+', text)) >= 3:
            return 'multi_sentence'
        else:
            return 'paragraph'
    
    def _create_parent_chunks(self, doc: Document) -> List[Document]:
        """Create parent chunks for hierarchical structure"""
        
        # Use larger chunk size for parent chunks
        parent_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size * 3,
            chunk_overlap=self.chunk_overlap * 2,
            add_start_index=True
        )
        
        parent_chunks = parent_splitter.split_documents([doc])
        
        # Mark as parent chunks
        for chunk in parent_chunks:
            chunk.metadata['chunk_level'] = 'parent'
            chunk.metadata['has_children'] = True
        
        return parent_chunks
    
    def _create_child_chunks(self, parent_chunk: Document) -> List[Document]:
        """Create child chunks within a parent chunk"""
        
        # Use smaller chunk size for child chunks
        child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size // 2,
            chunk_overlap=self.chunk_overlap // 2,
            add_start_index=True
        )
        
        child_chunks = child_splitter.split_documents([parent_chunk])
        
        # Mark as child chunks
        for i, chunk in enumerate(child_chunks):
            chunk.metadata['chunk_level'] = 'child'
            chunk.metadata['child_index'] = i
            chunk.metadata['parent_content_preview'] = parent_chunk.page_content[:100] + "..."
        
        return child_chunks
    
    def _segment_by_content_type(self, content: str) -> List[Dict[str, Any]]:
        """Segment content by type (text, formula, table, etc.)"""
        
        segments = []
        current_pos = 0
        
        # Find formulas
        for match in re.finditer(r'|'.join(self.formula_patterns), content):
            # Add text before formula
            if match.start() > current_pos:
                text_segment = content[current_pos:match.start()].strip()
                if text_segment:
                    segments.append({'type': 'text', 'content': text_segment})
            
            # Add formula segment
            segments.append({'type': 'formula', 'content': match.group()})
            current_pos = match.end()
        
        # Add remaining text
        if current_pos < len(content):
            remaining_text = content[current_pos:].strip()
            if remaining_text:
                segments.append({'type': 'text', 'content': remaining_text})
        
        # If no formulas found, treat entire content as text
        if not segments:
            segments.append({'type': 'text', 'content': content})
        
        return segments
    
    def _chunk_formulas(self, content: str) -> List[str]:
        """Special chunking for formula-heavy content"""
        
        # Keep formulas intact in their own chunks
        formulas = re.findall(r'|'.join(self.formula_patterns), content)
        
        chunks = []
        for formula in formulas:
            # Add some context around the formula
            formula_pos = content.find(formula)
            context_start = max(0, formula_pos - 100)
            context_end = min(len(content), formula_pos + len(formula) + 100)
            
            chunk_with_context = content[context_start:context_end]
            chunks.append(chunk_with_context)
        
        return chunks
    
    def _chunk_tables(self, content: str) -> List[str]:
        """Special chunking for table content"""
        
        # For now, treat tables as single chunks
        # Could be enhanced to split large tables by rows/columns
        return [content]
    
    def _chunk_lists(self, content: str) -> List[str]:
        """Special chunking for list content"""
        
        # Split lists by items, but keep related items together
        lines = content.split('\n')
        chunks = []
        current_chunk = []
        
        for line in lines:
            if re.match(r'|'.join(self.list_patterns), line):
                # Start of a new list item
                if current_chunk and len('\n'.join(current_chunk).split()) > self.chunk_size:
                    chunks.append('\n'.join(current_chunk))
                    current_chunk = [line]
                else:
                    current_chunk.append(line)
            else:
                current_chunk.append(line)
        
        # Add final chunk
        if current_chunk:
            chunks.append('\n'.join(current_chunk))
        
        return chunks
    
    def _chunk_regular_text(self, content: str) -> List[str]:
        """Regular text chunking with semantic awareness"""
        
        # Use semantic splitter for regular text
        chunks = self.semantic_splitter.split_text(content)
        return chunks
    
    def _extract_section_info(self, content: str) -> Optional[Dict[str, Any]]:
        """Extract section information from chunk content"""
        
        section_info = {}
        
        # Look for section headers
        for pattern in self.section_patterns:
            match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE)
            if match:
                section_info['section_header'] = match.group().strip()
                break
        
        # Extract chapter information
        chapter_match = re.search(r'Chapter\s+(\d+)', content, re.IGNORECASE)
        if chapter_match:
            section_info['chapter'] = chapter_match.group(1)
        
        return section_info if section_info else None
    
    def _calculate_chunk_importance(self, content: str) -> float:
        """Calculate importance score for a chunk"""
        
        importance = 0.0
        
        # Keywords that indicate important content
        important_keywords = [
            'definition', 'important', 'key', 'principle', 'law', 'theory',
            'formula', 'equation', 'concept', 'fundamental', 'essential'
        ]
        
        content_lower = content.lower()
        
        # Check for important keywords
        keyword_count = sum(1 for keyword in important_keywords if keyword in content_lower)
        importance += keyword_count * 0.1
        
        # Check for formulas/equations
        if re.search(r'|'.join(self.formula_patterns), content):
            importance += 0.3
        
        # Check for section headers
        if re.search(r'|'.join(self.section_patterns), content, re.MULTILINE):
            importance += 0.2
        
        # Check for lists/enumerations
        if re.search(r'|'.join(self.list_patterns), content, re.MULTILINE):
            importance += 0.1
        
        # Normalize to 0-1 range
        return min(1.0, importance)
    
    def create_chunk_embeddings_metadata(self, chunks: List[Document], 
                                       embedding_model_name: str) -> List[Document]:
        """Add embedding metadata to chunks for tracking"""
        
        for chunk in chunks:
            chunk.metadata.update({
                'embedding_model': embedding_model_name,
                'chunk_creation_timestamp': int(time.time()),
                'chunking_strategy': self.config.get('strategy', 'enhanced_recursive')
            })
        
        return chunks
    
    def optimize_chunk_overlap(self, chunks: List[Document]) -> List[Document]:
        """Optimize overlap between chunks for better context preservation"""
        
        optimized_chunks = []
        
        for i, chunk in enumerate(chunks):
            if i == 0:
                optimized_chunks.append(chunk)
                continue
            
            # Check overlap with previous chunk
            prev_chunk = optimized_chunks[-1]
            overlap_text = self._calculate_optimal_overlap(prev_chunk.page_content, chunk.page_content)
            
            # Adjust current chunk to include optimal overlap
            if overlap_text:
                chunk.page_content = overlap_text + chunk.page_content
                chunk.metadata['overlap_optimized'] = True
            
            optimized_chunks.append(chunk)
        
        return optimized_chunks
    
    def _calculate_optimal_overlap(self, prev_content: str, current_content: str) -> str:
        """Calculate optimal overlap between two chunks"""
        
        # Find natural overlap point (end of sentence, paragraph, etc.)
        prev_sentences = re.split(r'[.!?]+', prev_content)
        
        # Take last few sentences as overlap
        overlap_sentences = prev_sentences[-2:] if len(prev_sentences) > 2 else prev_sentences[-1:]
        overlap_text = '. '.join(sentence.strip() for sentence in overlap_sentences if sentence.strip())
        
        return overlap_text + '. ' if overlap_text else ""

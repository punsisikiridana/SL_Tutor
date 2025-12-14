"""
Improved RAG Configuration
=========================

Enhanced RAG system with multilingual support and better PDF processing.
"""

from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader, PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from dotenv import load_dotenv
import os
import logging
from typing import Optional, List, Any

load_dotenv()
logger = logging.getLogger("ImprovedRAG")


class ImprovedRAG:
    """
    Improved RAG system with:
    - Multilingual embedding support
    - Better text splitting for Sinhala
    - PDF quality validation
    """
    
    def __init__(
        self,
        pdf_folder_path: Optional[str] = None,
        embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        vector_store_path: Optional[str] = None,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        """
        Initialize improved RAG system.
        
        Args:
            pdf_folder_path: Path to PDF documents
            embedding_model: Multilingual embedding model name
            vector_store_path: Path to vector store
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.pdf_folder_path = pdf_folder_path or os.getenv('SOURCE_DATA')
        self.embedding_model_name = embedding_model
        self.vector_store_path = vector_store_path or os.getenv('VECTOR_STORE')
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        self.emb_model = self._get_embedding_model()
        
        logger.info(f"Initialized ImprovedRAG with {embedding_model}")
    
    def _get_embedding_model(self) -> HuggingFaceBgeEmbeddings:
        """
        Get multilingual embedding model.
        
        Options (in order of multilingual capability):
        1. paraphrase-multilingual-MiniLM-L12-v2 - Good balance, 384 dims
        2. intfloat/multilingual-e5-base - Better quality, 768 dims
        3. sentence-transformers/LaBSE - Best multilingual, 768 dims
        """
        
        model_kwargs = {
            'device': 'cpu',
            'trust_remote_code': True  # Required for some models
        }
        
        encode_kwargs = {
            'normalize_embeddings': True,  # For cosine similarity
            'batch_size': 32
        }
        
        logger.info(f"Loading embedding model: {self.embedding_model_name}")
        
        embeddings_model = HuggingFaceBgeEmbeddings(
            model_name=self.embedding_model_name,
            model_kwargs=model_kwargs,
            encode_kwargs=encode_kwargs,
        )
        
        return embeddings_model
    
    def load_docs(self, path: str) -> List[Any]:
        """
        Load documents from PDF directory.
        
        Args:
            path: Path to PDF directory
            
        Returns:
            List of loaded documents
        """
        logger.info(f"Loading documents from: {path}")
        
        loader = PyPDFDirectoryLoader(path)
        docs = loader.load()
        
        logger.info(f"Loaded {len(docs)} pages from PDFs")
        
        return docs
    
    def split_docs(self, docs: List[Any]) -> List[Any]:
        """
        Split documents into chunks using RecursiveCharacterTextSplitter.
        
        This is better for Sinhala text than TokenTextSplitter as it:
        - Respects sentence boundaries
        - Handles Unicode better
        - Maintains context better
        
        Args:
            docs: List of documents
            
        Returns:
            List of document chunks
        """
        
        # RecursiveCharacterTextSplitter is better for multilingual text
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", " ", ""]
        )
        
        documents = text_splitter.split_documents(docs)
        
        logger.info(f"Split into {len(documents)} chunks")
        
        return documents
    
    def populate_vector_db(self, validate_quality: bool = True):
        """
        Populate vector database from PDF documents.
        
        Args:
            validate_quality: Whether to validate PDF quality first
        """
        
        logger.info("Starting vector database population")
        
        # Load documents
        self.doc = self.load_docs(self.pdf_folder_path)
        
        if not self.doc:
            raise ValueError("No documents loaded. Check the PDF folder path.")
        
        # Optionally validate quality
        if validate_quality:
            logger.info("Validating document quality...")
            self._validate_document_quality(self.doc[:5])  # Check first 5 pages
        
        # Split documents
        self.documents = self.split_docs(self.doc)
        
        if not self.documents:
            raise ValueError("No documents found after splitting.")
        
        logger.info(f"Creating vector store with {len(self.documents)} chunks")
        
        # Create vector database
        db = Chroma.from_documents(
            self.documents,
            embedding=self.emb_model,
            persist_directory=self.vector_store_path
        )
        
        db.persist()
        
        logger.info(f"Vector database created at: {self.vector_store_path}")
    
    def _validate_document_quality(self, sample_docs: List[Any]):
        """Validate document quality (basic check)"""
        
        issues = []
        
        for i, doc in enumerate(sample_docs):
            content = doc.page_content
            
            # Check for very short content
            if len(content) < 50:
                issues.append(f"Page {i+1}: Very short content ({len(content)} chars)")
            
            # Check alphabetic ratio
            alpha_count = sum(c.isalpha() or c.isspace() for c in content)
            alpha_ratio = alpha_count / max(len(content), 1)
            
            if alpha_ratio < 0.5:
                issues.append(f"Page {i+1}: Low alphabetic ratio ({alpha_ratio:.2%})")
        
        if issues:
            logger.warning("Document quality issues detected:")
            for issue in issues:
                logger.warning(f"  - {issue}")
            logger.warning("Consider using the PDF quality checker tool for detailed analysis")
    
    def load_vector_db(self) -> Chroma:
        """
        Load vector database from disk.
        
        Returns:
            Chroma vector store
        """
        # Reduce telemetry noise
        os.environ["ANONYMIZED_TELEMETRY"] = "False"
        
        logger.info(f"Loading vector database from: {self.vector_store_path}")
        
        db = Chroma(
            persist_directory=self.vector_store_path,
            embedding_function=self.emb_model
        )
        
        return db
    
    def get_retriever(self, k: int = 4, search_type: str = "similarity") -> Any:
        """
        Get retriever for the vector database.
        
        Args:
            k: Number of documents to retrieve
            search_type: Type of search ("similarity" or "mmr")
            
        Returns:
            Retriever object
        """
        db = self.load_vector_db()
        
        retriever = db.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k}
        )
        
        logger.info(f"Created retriever (k={k}, search_type={search_type})")
        
        return retriever


# Convenience functions for backward compatibility

def get_improved_rag(
    language: str = "english",
    embedding_model: Optional[str] = None
) -> ImprovedRAG:
    """
    Get improved RAG system configured for language.
    
    Args:
        language: 'english' or 'sinhala'
        embedding_model: Override embedding model
        
    Returns:
        ImprovedRAG instance
    """
    
    # Default to multilingual model
    if embedding_model is None:
        embedding_model = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    
    # Get paths from environment or defaults
    if language == "sinhala":
        pdf_path = os.getenv('SOURCE_DATA_SINHALA', os.getenv('SOURCE_DATA'))
        vector_path = os.getenv('VECTOR_STORE_SINHALA', os.getenv('VECTOR_STORE'))
    else:
        pdf_path = os.getenv('SOURCE_DATA')
        vector_path = os.getenv('VECTOR_STORE')
    
    return ImprovedRAG(
        pdf_folder_path=pdf_path,
        embedding_model=embedding_model,
        vector_store_path=vector_path,
        chunk_size=500,
        chunk_overlap=50  # Added overlap for better context
    )


if __name__ == "__main__":
    """Test the improved RAG system"""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("\n" + "="*70)
    print("IMPROVED RAG SYSTEM TEST")
    print("="*70)
    
    # Test loading
    rag = get_improved_rag(language="sinhala")
    
    print(f"\n✅ Successfully initialized ImprovedRAG")
    print(f"   Embedding model: {rag.embedding_model_name}")
    print(f"   Chunk size: {rag.chunk_size}")
    print(f"   Chunk overlap: {rag.chunk_overlap}")
    
    try:
        retriever = rag.get_retriever()
        print(f"✅ Successfully loaded retriever")
        
        # Test retrieval
        test_query = "ප්‍රභාසංශ්ලේෂණය යනු කුමක්ද?"
        print(f"\n🔍 Testing retrieval with query: {test_query}")
        
        docs = retriever.get_relevant_documents(test_query)
        print(f"✅ Retrieved {len(docs)} documents")
        
        if docs:
            print(f"\n📄 Sample from top document:")
            print(f"   {docs[0].page_content[:200]}...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "="*70)




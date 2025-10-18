"""
Document Splitter Module
Handles semantic chunking and section detection of documents
"""

from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from src.config.settings import CHUNK_SIZE, CHUNK_OVERLAP


class SemanticDocumentSplitter:
    """Splits documents into semantic chunks with section detection"""
    
    # Section keywords for classification
    SECTION_KEYWORDS = {
        'summary': ['professional summary', 'summary', 'profile', 'about', 'objective'],
        'experience': ['work experience', 'experience', 'work history', 'employment', 'professional experience'],
        'education': ['education', 'academic', 'degree', 'university', 'bachelor', 'master'],
        'skills': ['skills', 'technologies', 'competencies', 'technical skills'],
        'languages': ['language', 'languages']
    }
    
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        """
        Initialize document splitter
        
        Args:
            chunk_size: Maximum size of each chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = self._create_splitter()
    
    def _create_splitter(self) -> RecursiveCharacterTextSplitter:
        """
        Create text splitter optimized for CV structure
        
        Returns:
            RecursiveCharacterTextSplitter: Configured text splitter
        """
        return RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=[
                "\n\n\n",      # Multiple line breaks (section separators)
                "\n\n",        # Double line breaks (paragraph separators)
                "\n",          # Single line breaks
                ". ",          # Sentence endings
                ", ",          # Comma separators
                " ",           # Word separators
                ""             # Character level (last resort)
            ],
            keep_separator=True  # Keep separators to maintain context
        )
    
    def detect_section_type(self, content: str) -> str:
        """
        Detect the section type based on content keywords
        
        Args:
            content: Text content to analyze
            
        Returns:
            str: Detected section type
        """
        content_lower = content.lower()
        
        # Check each section type
        for section_type, keywords in self.SECTION_KEYWORDS.items():
            if any(keyword in content_lower for keyword in keywords):
                return section_type
        
        return 'other'
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into semantic chunks with metadata enrichment
        
        Args:
            documents: List of documents to split
            
        Returns:
            List[Document]: List of chunked documents with metadata
        """
        print("\nSplitting documents into semantic chunks...")
        
        # Split documents
        splits = self.text_splitter.split_documents(documents)
        
        # Enrich with semantic metadata
        enhanced_splits = []
        for split in splits:
            # Detect section type
            section_type = self.detect_section_type(split.page_content)
            split.metadata['section_type'] = section_type
            
            # Add chunk length
            split.metadata['chunk_length'] = len(split.page_content)
            
            enhanced_splits.append(split)
        
        # Print statistics
        self._print_statistics(enhanced_splits)
        
        return enhanced_splits
    
    def _print_statistics(self, chunks: List[Document]):
        """
        Print statistics about the chunked documents
        
        Args:
            chunks: List of document chunks
        """
        print(f"✓ Created {len(chunks)} semantic chunks")
        
        # Count by section type
        section_counts = {}
        for chunk in chunks:
            section = chunk.metadata.get('section_type', 'other')
            section_counts[section] = section_counts.get(section, 0) + 1
        
        # Print distribution
        print(f"  - Summary sections: {section_counts.get('summary', 0)}")
        print(f"  - Experience sections: {section_counts.get('experience', 0)}")
        print(f"  - Education sections: {section_counts.get('education', 0)}")
        print(f"  - Skills sections: {section_counts.get('skills', 0)}")
        print(f"  - Other sections: {section_counts.get('other', 0)}")
    
    def split_text(self, text: str) -> List[str]:
        """
        Split a single text string into chunks
        
        Args:
            text: Text to split
            
        Returns:
            List[str]: List of text chunks
        """
        return self.text_splitter.split_text(text)

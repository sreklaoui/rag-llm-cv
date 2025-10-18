"""
Document Loader Module
Handles loading and parsing of PDF documents
"""

from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document


class CVDocumentLoader:
    """Loads and processes CV documents from PDFs"""
    
    def __init__(self, cv_directory: Path):
        """
        Initialize document loader
        
        Args:
            cv_directory: Path to directory containing CV PDFs
        """
        self.cv_directory = cv_directory
    
    @staticmethod
    def extract_candidate_name(text: str) -> str:
        """
        Extract candidate name from CV text (usually first line)
        
        Args:
            text: Full text of the CV
            
        Returns:
            str: Extracted candidate name or empty string
        """
        lines = text.strip().split('\n')
        if lines:
            # First line is usually the candidate name
            first_line = lines[0].strip()
            # Remove common titles and clean up
            first_line = first_line.replace('CV', '').replace('Resume', '').strip()
            # Validate it looks like a name (not too long, reasonable word count)
            if len(first_line) < 50 and len(first_line.split()) <= 4:
                return first_line
        return ""
    
    def load_documents(self) -> List[Document]:
        """
        Load all PDF documents from the directory
        
        Returns:
            List[Document]: List of loaded documents with metadata
            
        Raises:
            ValueError: If no PDF files found in directory
        """
        print(f"\nLoading CVs from {self.cv_directory}...")
        
        pdf_files = list(self.cv_directory.glob("*.pdf"))
        
        if not pdf_files:
            raise ValueError(f"No PDF files found in {self.cv_directory}")
        
        print(f"Found {len(pdf_files)} CV files")
        
        documents = []
        
        for pdf_path in pdf_files:
            try:
                # Load PDF
                loader = PyPDFLoader(str(pdf_path))
                pages = loader.load()
                
                # Extract candidate name from first page
                candidate_name = ""
                if pages:
                    candidate_name = self.extract_candidate_name(pages[0].page_content)
                    if not candidate_name:
                        # Fallback to filename
                        candidate_name = pdf_path.stem.replace('cv_', '').replace('_', ' ')
                
                # Add metadata to each page
                for page in pages:
                    page.metadata['source'] = pdf_path.name
                    page.metadata['cv_name'] = pdf_path.stem
                    page.metadata['candidate_name'] = candidate_name
                
                documents.extend(pages)
                print(f" ✓ Loaded: {pdf_path.name} ({candidate_name})")
                
            except Exception as e:
                print(f" ✗ Error loading {pdf_path.name}: {e}")
        
        print(f"\n✓ Total documents loaded: {len(documents)}")
        return documents
    
    def load_single_document(self, pdf_path: Path) -> List[Document]:
        """
        Load a single PDF document
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List[Document]: List of pages from the document
        """
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()
        
        # Extract candidate name
        candidate_name = ""
        if pages:
            candidate_name = self.extract_candidate_name(pages[0].page_content)
        
        # Add metadata
        for page in pages:
            page.metadata['source'] = pdf_path.name
            page.metadata['cv_name'] = pdf_path.stem
            page.metadata['candidate_name'] = candidate_name
        
        return pages

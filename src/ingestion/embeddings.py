"""
Embeddings Module
Handles initialization and management of embedding models
"""

from langchain_community.embeddings import HuggingFaceEmbeddings
from src.config.settings import EMBEDDING_MODEL, EMBEDDING_DEVICE


class EmbeddingsManager:
    """Manages embedding model initialization and operations"""
    
    def __init__(self, model_name: str = EMBEDDING_MODEL, device: str = EMBEDDING_DEVICE):
        """
        Initialize embeddings manager
        
        Args:
            model_name: Name of the HuggingFace model to use
            device: Device to run the model on ('cpu', 'cuda', 'mps')
        """
        self.model_name = model_name
        self.device = device
        self.embeddings = None
        
    def initialize(self) -> HuggingFaceEmbeddings:
        """
        Initialize the embedding model
        
        Returns:
            HuggingFaceEmbeddings: Initialized embeddings model
        """
        print(f"Loading embeddings model: {self.model_name}...")
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,
            model_kwargs={'device': self.device},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        print(f"✓ Embeddings model loaded successfully ({self.model_name})")
        return self.embeddings
    
    def get_embeddings(self) -> HuggingFaceEmbeddings:
        """
        Get the embeddings model, initializing if necessary
        
        Returns:
            HuggingFaceEmbeddings: The embeddings model
        """
        if self.embeddings is None:
            self.initialize()
        return self.embeddings
    
    def embed_text(self, text: str) -> list:
        """
        Embed a single text string
        
        Args:
            text: Text to embed
            
        Returns:
            list: Embedding vector
        """
        if self.embeddings is None:
            self.initialize()
        return self.embeddings.embed_query(text)
    
    def embed_documents(self, texts: list) -> list:
        """
        Embed multiple documents
        
        Args:
            texts: List of texts to embed
            
        Returns:
            list: List of embedding vectors
        """
        if self.embeddings is None:
            self.initialize()
        return self.embeddings.embed_documents(texts)

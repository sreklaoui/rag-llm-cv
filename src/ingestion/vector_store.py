"""
Vector Store Module
Handles ChromaDB vector store operations
"""

from typing import List, Optional
import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from langchain_community.embeddings import HuggingFaceEmbeddings

from src.config.settings import (
    CHROMA_HOST,
    CHROMA_PORT,
    COLLECTION_NAME,
    RETRIEVAL_K
)


class VectorStoreManager:
    """Manages ChromaDB vector store operations"""
    
    def __init__(
        self,
        host: str = CHROMA_HOST,
        port: int = CHROMA_PORT,
        collection_name: str = COLLECTION_NAME
    ):
        """
        Initialize vector store manager
        
        Args:
            host: ChromaDB host
            port: ChromaDB port
            collection_name: Name of the collection to use
        """
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.client = None
        self.vectorstore = None
    
    def connect(self) -> chromadb.HttpClient:
        """
        Connect to ChromaDB
        
        Returns:
            chromadb.HttpClient: Connected client
        """
        print(f"\nConnecting to ChromaDB at {self.host}:{self.port}...")
        
        self.client = chromadb.HttpClient(
            host=self.host,
            port=self.port,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Test connection
        heartbeat = self.client.heartbeat()
        print(f"✓ ChromaDB connected (heartbeat: {heartbeat})")
        
        return self.client
    
    def create_collection(
        self,
        documents: List[Document],
        embeddings: HuggingFaceEmbeddings,
        reset: bool = True
    ) -> Chroma:
        """
        Create or update vector store collection
        
        Args:
            documents: Documents to add to the collection
            embeddings: Embeddings model to use
            reset: Whether to delete existing collection first
            
        Returns:
            Chroma: Vector store instance
        """
        if self.client is None:
            self.connect()
        
        # Delete existing collection if reset is True
        if reset:
            try:
                self.client.delete_collection(name=self.collection_name)
                print(f"✓ Deleted existing collection: {self.collection_name}")
            except Exception:
                print(f"  Collection {self.collection_name} does not exist")
        
        # Create new collection
        print(f"\nCreating vector store collection: {self.collection_name}...")
        
        try:
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=embeddings,
                collection_name=self.collection_name,
                client=self.client
            )
            
            # Verify creation
            collection_info = self.client.get_collection(self.collection_name)
            count = collection_info.count()
            
            print(f"✓ Vector store created with {len(documents)} documents")
            print(f"✓ Verified: Collection '{self.collection_name}' contains {count} embeddings")
            
        except Exception as e:
            print(f"✗ Error creating vector store: {e}")
            raise
        
        return self.vectorstore
    
    def get_vectorstore(self, embeddings: HuggingFaceEmbeddings) -> Optional[Chroma]:
        """
        Get existing vector store
        
        Args:
            embeddings: Embeddings model to use
            
        Returns:
            Chroma: Vector store instance or None if not found
        """
        if self.vectorstore is not None:
            return self.vectorstore
        
        if self.client is None:
            self.connect()
        
        try:
            self.vectorstore = Chroma(
                client=self.client,
                collection_name=self.collection_name,
                embedding_function=embeddings
            )
            return self.vectorstore
        except Exception as e:
            print(f"✗ Error getting vector store: {e}")
            return None
    
    def search(
        self,
        query: str,
        k: int = RETRIEVAL_K,
        filter_dict: Optional[dict] = None
    ) -> List[Document]:
        """
        Search for similar documents
        
        Args:
            query: Search query
            k: Number of results to return
            filter_dict: Optional metadata filter
            
        Returns:
            List[Document]: List of similar documents
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized")
        
        if filter_dict:
            results = self.vectorstore.similarity_search(
                query,
                k=k,
                filter=filter_dict
            )
        else:
            results = self.vectorstore.similarity_search(query, k=k)
        
        return results
    
    def search_with_score(
        self,
        query: str,
        k: int = RETRIEVAL_K
    ) -> List[tuple]:
        """
        Search for similar documents with relevance scores
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List[tuple]: List of (document, score) tuples
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized")
        
        return self.vectorstore.similarity_search_with_score(query, k=k)
    
    def get_collection_stats(self) -> dict:
        """
        Get statistics about the collection
        
        Returns:
            dict: Collection statistics
        """
        if self.client is None:
            self.connect()
        
        try:
            collection = self.client.get_collection(self.collection_name)
            count = collection.count()
            
            # Get sample metadata
            results = collection.peek(limit=5)
            
            return {
                'name': self.collection_name,
                'count': count,
                'sample_metadata': results.get('metadatas', [])
            }
        except Exception as e:
            return {'error': str(e)}

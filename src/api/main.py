"""
Chat Backend using FastAPI, LangChain, and OpenAI GPT-3.5-turbo
Provides API endpoints for the CV screening chat interface
"""
from typing import List, Dict, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chromadb
from chromadb.config import Settings

from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA
from dotenv import load_dotenv

# Import centralized config
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from src.config.settings import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    CHROMA_HOST,
    CHROMA_PORT,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    EMBEDDING_DEVICE,
    API_HOST,
    API_PORT,
    ASSISTANT_PROMPT_TEMPLATE,
)

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="CV Screener Chat API",
    description="AI-powered chat interface for screening CVs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
embeddings = None
vectorstore = None
qa_chain = None


# Pydantic models
class ChatRequest(BaseModel):
    question: str
    k: Optional[int] = 4  # Number of documents to retrieve


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, str]]


def initialize_embeddings():
    """Initialize HuggingFace embeddings"""
    global embeddings
    
    print("Loading embeddings model...")
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': EMBEDDING_DEVICE},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("Embeddings loaded")


def initialize_vectorstore():
    """Initialize connection to ChromaDB"""
    global vectorstore
    
    print(f"Connecting to ChromaDB at {CHROMA_HOST}:{CHROMA_PORT}...")
    
    try:
        chroma_client = chromadb.HttpClient(
            host=CHROMA_HOST,
            port=CHROMA_PORT,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Test connection
        chroma_client.heartbeat()
        
        vectorstore = Chroma(
            client=chroma_client,
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings
        )
        
        print("Connected to ChromaDB")
        
    except Exception as e:
        print(f"Failed to connect to ChromaDB: {e}")


def format_docs_with_metadata(docs):
    """Format documents with candidate names from metadata"""
    formatted_parts = []
    for doc in docs:
        candidate_name = doc.metadata.get('candidate_name', 'Unknown Candidate')
        section_type = doc.metadata.get('section_type', 'general')
        content = doc.page_content.strip()
        
        formatted_parts.append(f"**{candidate_name}** ({section_type}):\n{content}")
    
    return "\n\n".join(formatted_parts)


def initialize_qa_chain():
    """Initialize the QA chain with OpenAI"""
    global qa_chain
    
    print("Initializing QA chain with OpenAI GPT-3.5-turbo...")
    
    llm = ChatOpenAI(
        model_name=OPENAI_MODEL,
        temperature=0.3,
        openai_api_key=OPENAI_API_KEY
    )
    
    PROMPT = PromptTemplate(
        template=ASSISTANT_PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )
    
    # Create retriever
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 5, "lambda_mult": 0.7}
    )
    
    # Create custom document prompt that includes metadata
    
    document_prompt = PromptTemplate(
        input_variables=["page_content", "candidate_name", "section_type"],
        template="**{candidate_name}** ({section_type}):\n{page_content}"
    )
    
    # Create QA chain with custom document formatting
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={
            "prompt": PROMPT,
            "document_prompt": document_prompt,
            "document_variable_name": "context"
        }
    )
    
    print("QA chain initialized")


@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup"""
    print("\n" + "=" * 60)
    print("Starting CV Screener Chat Backend")
    print("=" * 60)
    
    initialize_embeddings()
    initialize_vectorstore()
    initialize_qa_chain()
    
    print("=" * 60)
    print("Backend ready!")
    print("=" * 60 + "\n")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint - ask questions about CVs
    
    Example questions:
    - "Who has experience with Python?"
    - "Which candidates graduated from UPC?"
    - "Find candidates with machine learning skills"
    - "Summarize the profile of [candidate name]"
    """
    
    if qa_chain is None:
        raise HTTPException(status_code=503, detail="QA chain not initialized")
    
    try:
        # Query the QA chain
        result = qa_chain.invoke({"query": request.question})
        
        # Extract answer and sources
        answer = result.get("result", "")
        source_documents = result.get("source_documents", [])
        
        # Format sources
        sources = []
        seen_sources = set()
        
        for doc in source_documents:
            source_name = doc.metadata.get("source", "Unknown")
            
            # Avoid duplicate sources
            if source_name not in seen_sources:
                sources.append({
                    "name": source_name,
                    "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                })
                seen_sources.add(source_name)
        
        return {
            "answer": answer,
            "sources": sources
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.get("/stats")
async def get_stats():
    """Get statistics about the CV database"""
    
    if vectorstore is None:
        raise HTTPException(status_code=503, detail="Vector store not initialized")
    
    try:
        # Get collection info
        collection = vectorstore._collection
        count = collection.count()
        
        return {
            "total_documents": count,
            "collection_name": COLLECTION_NAME,
            "embedding_model": EMBEDDING_MODEL,
            "llm_model": OPENAI_MODEL
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "=" * 60)
    print("Starting CV Screener Chat Backend Server")
    print("=" * 60)
    print("API will be available at: http://localhost:8001")
    print("API docs at: http://localhost:8001/docs")
    print("=" * 60 + "\n")
    
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="info"
    )

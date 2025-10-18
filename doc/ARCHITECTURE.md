# Architecture Overview

## System Architecture

This document provides a detailed overview of the AI-Powered CV Screener architecture.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                      (src/frontend/index.html)                  │
│                                                                 │
│  - Modern chat interface with gradient design                   │
│  - Real-time question/answer display                            │
│  - Source attribution with candidate names                      │
│  - Suggested questions                                          │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/REST (CORS enabled)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                            │
│                      (src/api/main.py)                          │
│                                                                 │
│  Endpoints:                                                     │
│  - POST /chat          → Process questions with RAG             │
│  - GET  /health        → Health check                           │
│  - GET  /stats         → System statistics                      │
│                                                                 │
│  Components:                                                    │
│  - Custom document formatter (includes candidate names)         │
│  - LangChain RetrievalQA with custom prompts                    │
│  - MMR retriever (k=5, lambda=0.7)                              │
└────────┬────────────────────────────┬─────────────────────────┬─┘
         │                            │                         │
         │ Query + Context            │ Embeddings              │ LLM
         │                            │                         │
         ▼                            ▼                         ▼
┌─────────────────┐         ┌─────────────────┐      ┌─────────────────┐
│   ChromaDB      │         │  HuggingFace    │      │  OpenAI API     │
│  (Docker)       │◄────────│  GTE-Base       │      │  GPT-3.5-turbo  │
│  Port: 8000     │         │  Embeddings     │      │                 │
│                 │         │                 │      │  - Chat answers │
│  Storage:       │         │  Model:         │      │  - CV generation│
│  ./data/        │         │  thenlper/      │      │                 │
│  chroma_db/     │         │  gte-base       │      │  Temperature:   │
│                 │         │                 │      │  0.3            │
│  - Persistent   │         │  Dimensions:    │      │                 │
│  - 109 chunks   │         │  768            │      │                 │
│  - MMR search   │         │                 │      │                 │
│  - Metadata:    │         │  Device: cpu    │      │                 │
│    • candidate  │         │  Normalized     │      │                 │
│    • section    │         │                 │      │                 │
│    • cv_name    │         │                 │      │                 │
└─────────────────┘         └─────────────────┘      └─────────────────┘
         ▲                                                     │
         │                                                     │
         │ Ingestion Pipeline                                 │ CV Generation
         │ (Semantic chunking)                                │
┌────────┴──────────────────┐                    ┌────────────▼──────────┐
│  RAG Ingestion Pipeline   │                    │  CV Generation        │
│  (src/ingestion/          │                    │  (src/data_generation)│
│   rag_pipeline.py)        │                    │                       │
│                           │                    │  - OpenAI GPT-3.5     │
│  1. Load PDFs (PyPDF)     │                    │  - ReportLab PDF      │
│  2. Extract candidate     │                    │  - 30 diverse CVs     │
│     names (first line)    │                    │  - Metadata JSON      │
│  3. Semantic chunking:    │                    │                       │
│     • Size: 1000 chars    │                    │  Sections:            │
│     • Overlap: 200        │                    │  - Professional       │
│     • Detect sections:    │                    │    Summary            │
│       - Summary (32)      │                    │  - Work Experience    │
│       - Experience (16)   │                    │  - Education          │
│       - Education (47)    │                    │  - Skills             │
│       - Skills (9)        │                    │  - Languages          │
│  4. Add metadata:         │                    │                       │
│     • candidate_name      │                    │                       │
│     • section_type        │                    │                       │
│     • chunk_length        │                    │                       │
│  5. Generate embeddings   │                    │                       │
│  6. Store in ChromaDB     │                    │                       │
└───────────────────────────┘                    └───────────────────────┘
         ▲                                                     │
         │                                                     │
         └─────────────────────────────────────────────────────┘
                    data/generated_cvs/ (30 CVs)
```

## Module Architecture

### 1. Configuration Layer (`src/config/`)

**Purpose**: Centralized configuration management

```python
settings.py
├── Environment variables
├── Path configurations
├── Model settings
├── API configurations
└── Business logic constants
```

**Key Responsibilities**:
- Load environment variables
- Define data directories
- Configure model parameters
- Set API endpoints and ports

### 2. Data Generation Layer (`src/data_generation/`)

**Purpose**: Generate synthetic CV data

```
generate_cvs.py
├── OpenAI API integration
├── PDF generation (ReportLab)
├── Avatar generation
└── Metadata creation
```

**Flow**:
1. Select random job role
2. Generate CV content via OpenAI GPT-3.5-turbo
3. Create PDF with professional layout
4. Save PDF and JSON metadata
5. Repeat for N candidates

### 3. Ingestion Layer (`src/ingestion/`) - **Modular Architecture**

**Purpose**: Process CVs and create searchable vector store with semantic chunking

**New Modular Structure**:
```
src/ingestion/
├── __init__.py              → Package exports
├── embeddings.py            → EmbeddingsManager
├── document_loader.py       → CVDocumentLoader
├── document_splitter.py     → SemanticDocumentSplitter
├── vector_store.py          → VectorStoreManager
└── rag_pipeline.py          → CVRAGPipeline (Orchestrator)
```

**Components**:

**A. EmbeddingsManager** (`embeddings.py`)
- Manages HuggingFace GTE-Base model (768 dimensions)
- Handles device configuration (CPU/CUDA/MPS)
- Provides embedding generation for texts and documents
- Normalizes embeddings for better similarity search

**B. CVDocumentLoader** (`document_loader.py`)
- Loads PDFs from directory
- Extracts candidate names from CV first line
- Adds rich metadata (source, cv_name, candidate_name)
- Handles errors gracefully

**C. SemanticDocumentSplitter** (`document_splitter.py`)
- Splits into semantic chunks (800 chars, 150 overlap)
- Detects section types automatically
- Adds metadata: section_type, chunk_length
- Optimized separators for CV structure

**D. VectorStoreManager** (`vector_store.py`)
- Connects to ChromaDB (Docker or local)
- Creates and manages collections
- Performs similarity search (MMR)
- Provides collection statistics

**E. CVRAGPipeline** (`rag_pipeline.py`)
- Main orchestrator coordinating all components
- Provides high-level pipeline methods
- Maintains backward compatibility
- Runs complete end-to-end pipeline

**Flow**:
1. **Document Loading** (CVDocumentLoader)
   - Load PDFs, extract candidate names, add metadata
2. **Semantic Splitting** (SemanticDocumentSplitter)
   - Split into chunks, detect sections, enrich metadata
3. **Embedding Generation** (EmbeddingsManager)
   - Generate 768-dim vectors, normalize embeddings
4. **Vector Store Creation** (VectorStoreManager)
   - Connect to ChromaDB, create collection, store embeddings
5. **Ready for Search** (MMR retrieval)

**Semantic Section Detection**:
- **Summary**: professional summary, profile, objective
- **Experience**: work experience, employment history
- **Education**: degrees, universities, academic background
- **Skills**: technical skills, competencies
- **Languages**: language proficiencies

**Benefits of Modular Design**:
- Separation of concerns (single responsibility per module)
- Independent testing of each component
- Easy to maintain and extend
- Reusable components
- Professional code structure

### 4. API Layer (`src/api/`)

**Purpose**: REST API for chat interface with custom document formatting

```
main.py (FastAPI app)
├── format_docs_with_metadata() → Format context with names
├── initialize_embeddings()     → Load GTE-Base model
├── initialize_vectorstore()    → Connect to ChromaDB
├── initialize_qa_chain()       → Setup custom RAG chain
├── POST /chat                  → Process questions
├── GET /health                 → Health check
└── GET /stats                  → System info
```

**Chat Flow**:
1. Receive question from frontend
2. Embed question using GTE-Base (768 dimensions)
3. MMR search in ChromaDB (k=5, lambda=0.7)
4. Retrieve top-5 relevant document chunks
5. Format context with candidate names and sections:
   ```
   **Candidate Name** (section_type):
   content
   ```
6. Pass formatted context + question to GPT-3.5-turbo
7. LLM generates answer with candidate names
8. Return answer with source documents
9. Frontend displays with attribution

**Custom Prompt Engineering**:
- Acts as experienced technical recruiter
- Always mentions candidate names
- Conversational, natural tone
- Clear source attribution

### 5. Frontend Layer (`src/frontend/`)

**Purpose**: User interface for chat

```
index.html
├── Chat UI
├── Message display
├── Source attribution
└── API integration
```

**Features**:
- Modern gradient design
- Real-time chat interface
- Source document display
- Suggested questions
- Loading states

## Data Flow

### CV Generation Flow

```
User triggers generation
    ↓
generate_cvs.py
    ↓
OpenAI API (GPT-3.5-turbo)
    ↓
Generate CV content (JSON)
    ↓
ReportLab PDF generation
    ↓
Save to data/generated_cvs/
    ├── cv_XX_Name.pdf
    └── cv_XX_metadata.json
```

### Ingestion Flow

```
User triggers: make process-cvs
    ↓
rag_pipeline.py (CVRAGPipeline)
    ↓
Load PDFs from data/generated_cvs/
    ↓
Extract candidate name (first line)
    ↓
PyPDFLoader text extraction
    ↓
RecursiveCharacterTextSplitter
  • chunk_size: 1000
  • chunk_overlap: 200
  • separators: \n\n\n, \n\n, \n, ., ,
    ↓
Semantic section detection
  • Analyze content keywords
  • Classify: summary/experience/education/skills
    ↓
Add metadata to each chunk
  • candidate_name: "John Smith"
  • section_type: "education"
  • chunk_length: 850
  • cv_name: "cv_01_John_Smith"
    ↓
HuggingFace GTE-Base embeddings
  • Model: thenlper/gte-base
  • Dimensions: 768
  • Normalized: True
    ↓
ChromaDB vector store (Docker)
  • Persistent: ./data/chroma_db/
  • Collection: cv_collection
  • Total chunks: 109
    ↓
Ready for queries with MMR retrieval
```

### Query Flow

```
User asks: "Who graduated from UPC?"
    ↓
Frontend (POST /chat)
    ↓
FastAPI backend receives question
    ↓
Embed question using GTE-Base
  • Convert text → 768-dim vector
    ↓
ChromaDB MMR search
  • Maximal Marginal Relevance
  • k=5 documents
  • lambda_mult=0.7 (diversity)
    ↓
Retrieve top-5 relevant chunks with metadata
  [{
    content: "Bachelor CS from UPC 2010-2014",
    metadata: {
      candidate_name: "Isabella Costa",
      section_type: "education"
    }
  }, ...]
    ↓
Format context with custom document prompt
  **Isabella Costa** (education):
  Bachelor of Science in Computer Science
  UPC (Universitat Politècnica de Catalunya) | 2010-2014
  
  **Laura Dimitrova** (education):
  ...
    ↓
LangChain RetrievalQA
  • Custom prompt template
  • Acts as technical recruiter
    ↓
OpenAI GPT-3.5-turbo
  • Temperature: 0.3
  • Context + Question → Answer
    ↓
Generate answer with candidate names
  "Isabella Costa graduated from UPC with a
   Bachelor's in Computer Science (2010-2014)"
    ↓
Return JSON response
  {
    answer: "...",
    sources: [{cv_name: "cv_05_Isabella_Costa", ...}]
  }
    ↓
Frontend displays answer + sources
```

## Technology Choices

### Why ChromaDB?
- **Local-first**: Runs in Docker, no cloud dependencies
- **Lightweight**: Easy to set up and manage
- **Python-native**: Excellent LangChain integration
- **Persistent**: Data survives container restarts

### Why HuggingFace GTE-Base?
- **High Quality**: Better semantic understanding than MiniLM
- **768 Dimensions**: Rich vector representations
- **Efficient**: ~220MB model size, reasonable for local use
- **Fast**: Quick embedding generation on CPU
- **Local**: No API costs, runs locally
- **Normalized**: Embeddings normalized for better similarity search

### Why OpenAI GPT-3.5-turbo?
- **Cost-effective**: Cheapest OpenAI model
- **Fast**: Low latency responses
- **Capable**: Sufficient for CV screening
- **Reliable**: Production-ready

### Why LangChain?
- **Abstraction**: Simplifies RAG implementation
- **Flexibility**: Easy to swap components
- **Integration**: Works with all major LLMs/vector stores
- **Community**: Well-documented and maintained

## Scalability Considerations

### Current Limitations
- Single-threaded processing
- In-memory embeddings
- No caching layer
- Local storage only

### Potential Improvements

1. **Horizontal Scaling**
   - Deploy multiple API instances
   - Load balancer for distribution
   - Shared ChromaDB cluster

2. **Performance Optimization**
   - Redis caching for frequent queries
   - Async processing for CV generation
   - Batch embedding generation
   - Connection pooling

3. **Production Readiness**
   - Authentication/authorization
   - Rate limiting
   - Monitoring and logging
   - Error tracking (Sentry)
   - Metrics (Prometheus)

4. **Data Management**
   - Database for CV metadata
   - S3/GCS for PDF storage
   - Backup and recovery
   - Data versioning

## Security Architecture

### Current Security Measures
- Environment variables for secrets
- CORS configuration
- Input validation
- Error handling

### Production Security Checklist
- [ ] API authentication (JWT)
- [ ] Rate limiting
- [ ] Input sanitization
- [ ] SQL injection prevention
- [ ] XSS protection
- [ ] HTTPS only
- [ ] API key rotation
- [ ] Audit logging
- [ ] Data encryption at rest
- [ ] Network isolation

## Deployment Architecture

### Local Development
```
Developer Machine
├── Docker (ChromaDB)
│   ├── Image: chromadb/chroma:latest
│   ├── Port: 8000
│   ├── Volume: ./data/chroma_db:/chroma/chroma
│   ├── Command: run --path /chroma/chroma --host 0.0.0.0
│   └── Persistent storage enabled
├── Python Virtual Environment (.venv)
│   ├── FastAPI backend (port 8001)
│   ├── RAG pipeline scripts
│   ├── CV generation scripts
│   └── Dependencies: requirements.txt
└── Browser (Frontend)
    └── Static HTML/CSS/JS
```

**Makefile Commands**:
- `make install` - Install Python dependencies
- `make start-docker` - Start ChromaDB container
- `make generate-cvs` - Generate 30 CVs using OpenAI
- `make process-cvs` - Process CVs and create vector store
- `make start-backend` - Start FastAPI backend
- `make start-frontend` - Open frontend in browser
- `make stop` - Stop Docker containers
- `make clean` - Clean generated files

### Production Deployment (Example)
```
Cloud Infrastructure
├── Container Orchestration (K8s)
│   ├── API Pods (FastAPI)
│   ├── ChromaDB StatefulSet
│   └── Ingress Controller
├── Object Storage (S3/GCS)
│   └── CV PDFs
├── Secrets Management (Vault)
│   └── API Keys
└── Monitoring Stack
    ├── Prometheus
    ├── Grafana
    └── ELK Stack
```

## Configuration Management

All configuration is centralized in `src/config/settings.py`:

```python
# Current configuration
PROJECT_ROOT = /home/said/Documents/Labs/portfolio/rag-cv
    ↓
DATA_DIR
    ├── CV_DIR = data/generated_cvs/
    └── CHROMA_PERSIST_DIR = data/chroma_db/
    
MODELS
    ├── OPENAI_MODEL = gpt-3.5-turbo
    └── EMBEDDING_MODEL = thenlper/gte-base
    └── EMBEDDING_DEVICE = cpu
    
CHROMADB
    ├── CHROMA_HOST = localhost
    ├── CHROMA_PORT = 8000
    └── COLLECTION_NAME = cv_collection
    
API
    ├── API_HOST = 0.0.0.0
    └── API_PORT = 8001
    
RAG_PARAMS
    ├── CHUNK_SIZE = 1000
    ├── CHUNK_OVERLAP = 200
    └── RETRIEVAL_K = 5
    
PROMPT
    └── ASSISTANT_PROMPT_TEMPLATE
        • Acts as technical recruiter
        • Mentions candidate names
        • Conversational tone
```

## Error Handling Strategy

### Graceful Degradation
1. ChromaDB connection fails → Fallback to local storage
2. OpenAI API fails → Return error with retry suggestion
3. PDF parsing fails → Skip file, continue processing
4. Embedding fails → Log error, use fallback

### Error Propagation
```
Frontend
    ↓ (HTTP errors)
API Layer
    ↓ (Python exceptions)
Service Layer
    ↓ (Logged errors)
External Services
```

## Monitoring Points

### Key Metrics
- API response time
- Query success rate
- Embedding generation time (GTE-Base)
- Vector search latency (MMR)
- OpenAI API costs
- ChromaDB storage size
- Number of chunks indexed (currently: 109)
- Chunk distribution by section type

### Health Checks
- `/health` endpoint
- ChromaDB connectivity (localhost:8000)
- OpenAI API availability
- Disk space (./data/chroma_db/)
- Memory usage
- Collection existence and count

## Testing Architecture

### Test Structure - Modular Design

```
tests/
├── __init__.py                    # Package initialization
├── conftest.py                    # Shared fixtures and configuration
├── pytest.ini                     # Pytest configuration
├── README.md                      # Test documentation
├── test_config.py                 # Configuration tests (11 tests)
├── test_api.py                    # API endpoint tests (7 tests)
├── test_embeddings.py             # EmbeddingsManager tests (9 tests)
├── test_document_loader.py        # CVDocumentLoader tests (10 tests)
├── test_document_splitter.py      # SemanticDocumentSplitter tests (14 tests)
├── test_vector_store.py           # VectorStoreManager tests (8 tests)
└── test_rag_pipeline.py           # CVRAGPipeline tests (11 tests)
```

### Test Coverage by Module

**1. Embeddings Tests** (`test_embeddings.py`)
- Model initialization and configuration
- Text and document embedding
- Vector normalization
- Embedding consistency

**2. Document Loader Tests** (`test_document_loader.py`)
- PDF loading and parsing
- Candidate name extraction
- Metadata enrichment
- Error handling

**3. Document Splitter Tests** (`test_document_splitter.py`)
- Semantic chunking
- Section type detection
- Chunk size validation
- Metadata preservation

**4. Vector Store Tests** (`test_vector_store.py`)
- ChromaDB connection
- Collection management
- Similarity search
- Integration workflows

**5. RAG Pipeline Tests** (`test_rag_pipeline.py`)
- Component orchestration
- End-to-end pipeline
- Backward compatibility
- Search functionality

### Test Execution

```bash
# All unit tests
make test-unit

# Specific module
pytest tests/test_embeddings.py -v
pytest tests/test_document_loader.py -v

# Integration tests only
pytest tests/ -v -m integration

# With coverage
make test-coverage
```

### Test Statistics
- **Total Tests**: ~70 tests
- **Unit Tests**: ~56 tests
- **Integration Tests**: ~14 tests
- **Coverage**: All major components

## Key Features Summary

### Current Implementation
- **Modular Architecture**: 5 specialized modules for ingestion pipeline  
- **Semantic Chunking**: Intelligent section detection (summary, experience, education, skills)  
- **Candidate Name Extraction**: Automatic extraction from CV first line  
- **Rich Metadata**: candidate_name, section_type, chunk_length in every chunk  
- **Custom Context Formatting**: Documents formatted with candidate names for LLM  
- **MMR Retrieval**: Maximal Marginal Relevance for diverse results  
- **Persistent Storage**: ChromaDB data survives container restarts  
- **GTE-Base Embeddings**: 768-dimensional high-quality embeddings  
- **Custom Prompts**: Recruiter-style conversational responses  
- **Source Attribution**: Every answer includes source CVs  
- **Comprehensive Testing**: 70+ tests covering all components  

### Statistics
- **Total CVs**: 30 diverse candidates
- **Total Chunks**: 109 semantic chunks
  - Summary sections: 32
  - Experience sections: 16
  - Education sections: 47
  - Skills sections: 9
- **Embedding Model**: thenlper/gte-base (768 dims)
- **LLM**: OpenAI GPT-3.5-turbo (temperature: 0.3)
- **Retrieval**: MMR with k=5, lambda=0.7
- **Test Coverage**: 70+ tests across 7 test files

---

**Last Updated**: 2025-10-18  
**Version**: 2.0 - Modular architecture with comprehensive testing

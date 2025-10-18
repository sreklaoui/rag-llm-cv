# AI-Powered CV Screener

An intelligent chat application that allows you to ask questions about a collection of CVs using RAG (Retrieval-Augmented Generation) technology.

## Features

- **AI-Generated CVs**: 30 realistic fake CVs generated using OpenAI GPT-3.5-turbo
- **Local Vector Store**: ChromaDB running in Docker with HuggingFace MiniLM embeddings
- **RAG Pipeline**: LangChain-powered retrieval system for accurate CV information
- **Chat Interface**: Modern, responsive web UI for natural language queries
- **Source Attribution**: See which CVs were used to answer your questions
- **Modular Architecture**: Clean separation of concerns following AI/ML engineering best practices

## Architecture

```
┌─────────────────┐
│  Frontend UI    │ (HTML/CSS/JS)
│  src/frontend/  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI        │ (Python)
│  Backend        │
│  src/api/       │
│  (Port: 8001)   │
└────────┬────────┘
         │
         ├──────────────┐
         ▼              ▼
┌─────────────────┐  ┌─────────────────┐
│  ChromaDB       │  │  OpenAI         │
│  Vector Store   │  │  GPT-3.5-turbo  │
│  (Port: 8000)   │  │  (API)          │
└─────────────────┘  └─────────────────┘
         ▲
         │
┌─────────────────┐
│  HuggingFace    │
│  MiniLM         │
│  Embeddings     │
└─────────────────┘
```

## Project Structure

```
rag-cv/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py           # Centralized configuration
│   ├── data_generation/
│   │   ├── __init__.py
│   │   └── generate_cvs.py       # CV generation with OpenAI
│   ├── ingestion/
│   │   ├── __init__.py
│   │   └── rag_pipeline.py       # RAG processing pipeline
│   ├── api/
│   │   ├── __init__.py
│   │   └── main.py               # FastAPI backend server
│   └── frontend/
│       └── index.html            # Chat UI
├── data/
│   ├── generated_cvs/            # Generated CVs (created at runtime)
│   └── chroma_db/                # Vector store (created at runtime)
├── docker-compose.yml            # ChromaDB setup
├── requirements.txt              # Python dependencies
├── Makefile                      # Automation commands
├── .env.example                  # Environment template
├── .gitignore
└── README.md                     # This file
```

### Architecture Highlights

- **`src/config/`**: Centralized configuration management
- **`src/data_generation/`**: Synthetic data creation module
- **`src/ingestion/`**: Data processing and vector store creation
- **`src/api/`**: REST API for chat interface
- **`src/frontend/`**: User interface
- **`data/`**: Runtime data storage (gitignored)

## Prerequisites

- Python 3.8+
- Docker and Docker Compose
- OpenAI API key

## Quick Start

### Prerequisites

- Python 3.8+
- Docker and Docker Compose
- OpenAI API key

### Setup Options

#### Option 1: Automated Setup (Recommended)

```bash
# Complete automated setup
make setup-full
```

This will:
- Check all prerequisites (Python, Docker, API key)
- Create Python virtual environment (.venv)
- Install all dependencies
- Create data directories
- Start ChromaDB in Docker
- Verify everything is working

#### Option 2: Manual Setup

1. **Check prerequisites**:
```bash
make check-env
```

2. **Create virtual environment**:
```bash
make create-venv
source .venv/bin/activate
```

3. **Install dependencies**:
```bash
make install
```

4. **Start Docker services**:
```bash
make start-docker
```

#### Option 3: Using setup.sh (Legacy)

```bash
bash setup.sh
```

### Configure API Key

Before running, ensure your OpenAI API key is set in `.env`:

```bash
# .env file
OPENAI_API_KEY=your_openai_api_key_here
```

Get your API key from: https://platform.openai.com/api-keys

### Usage

1. **Generate CVs** (30 synthetic CVs):
```bash
make generate-cvs
```

This creates 30 realistic CVs in the `data/generated_cvs/` directory using OpenAI.

### 5. Process CVs (Create Vector Store)

```bash
make process-cvs
```

This:
- Extracts text from PDF CVs
- Creates embeddings using HuggingFace MiniLM
- Stores vectors in ChromaDB

### 6. Start Backend Server

```bash
make start-backend
```

The API will be available at `http://localhost:8001`

### 7. Open Frontend

In a new terminal or browser:
```bash
make start-frontend
```

Or manually open `src/frontend/index.html` in your browser.

## Usage

### Example Questions

Try asking:
- "Who has experience with Python?"
- "Which candidates graduated from UPC?"
- "Find candidates with machine learning experience"
- "Who are the most experienced developers?"
- "Summarize the profile of [candidate name]"

### API Endpoints

**POST /chat**
```json
{
  "question": "Who has Python experience?",
  "k": 4
}
```

Response:
```json
{
  "answer": "Based on the CVs, several candidates have Python experience...",
  "sources": [
    {
      "name": "cv_01_John_Doe.pdf",
      "content": "..."
    }
  ]
}
```

**GET /stats**
```json
{
  "total_documents": 120,
  "collection_name": "cv_collection",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "llm_model": "gpt-3.5-turbo"
}
```

**GET /health**
```json
{
  "status": "healthy",
  "message": "All systems operational"
}
```

## Technology Stack

### Backend
- **FastAPI**: Web framework for the API
- **LangChain**: RAG orchestration framework
- **OpenAI GPT-3.5-turbo**: LLM for chat (cheapest option)
- **ChromaDB**: Vector database for embeddings
- **HuggingFace Transformers**: MiniLM embeddings model
- **PyPDF**: PDF text extraction
- **ReportLab**: PDF generation

### Frontend
- **HTML/CSS/JavaScript**: Simple, modern UI
- **Vanilla JS**: No framework dependencies

### Infrastructure
- **Docker**: ChromaDB containerization
- **Docker Compose**: Service orchestration

## Configuration

### Environment Variables

Create a `.env` file:
```bash
OPENAI_API_KEY=your_openai_api_key
CHROMA_HOST=localhost
CHROMA_PORT=8000
```

### Centralized Settings

All configuration is managed in `src/config/settings.py`:

```python
# Data directories
CV_DIR = PROJECT_ROOT / "data" / "generated_cvs"
CHROMA_DB_DIR = PROJECT_ROOT / "data" / "chroma_db"

# Model configuration
OPENAI_MODEL = "gpt-3.5-turbo"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# RAG parameters
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVAL_K = 4

# CV generation
NUM_CVS_TO_GENERATE = 30
```

### Customization

**Change number of CVs:**
Edit `src/config/settings.py`:
```python
NUM_CVS_TO_GENERATE = 50  # Change this value
```

**Change embedding model:**
Edit `src/config/settings.py`:
```python
EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"  # Better quality
```

**Change LLM model:**
Edit `src/config/settings.py`:
```python
OPENAI_MODEL = "gpt-4"  # More powerful but expensive
```

## Troubleshooting

### ChromaDB Connection Error

If you see "Could not connect to ChromaDB":
```bash
# Check if Docker is running
docker ps

# Restart ChromaDB
make stop
make start-docker
```

### OpenAI API Error

Ensure your API key is set:
```bash
echo $OPENAI_API_KEY
```

### Import Errors

Make sure you're running from the project root:
```bash
# Run from project root
cd /path/to/rag-cv
python -m src.api.main
```

### Port Already in Use

Change ports in `src/config/settings.py`:
```python
API_PORT = 8002  # Change if 8001 is taken
CHROMA_PORT = 8003  # Change if 8000 is taken
```

## Performance

- **CV Generation**: ~2-3 minutes for 30 CVs
- **Vector Store Creation**: ~1-2 minutes
- **Query Response Time**: ~2-5 seconds
- **Embedding Model Size**: ~80MB (MiniLM)

## Cost Estimation

Using OpenAI GPT-3.5-turbo (cheapest option):
- **CV Generation**: ~$0.10-0.20 for 30 CVs
- **Chat Queries**: ~$0.001-0.002 per query

## Design Principles

This project follows AI/ML engineering best practices:

1. **Separation of Concerns**: Clear module boundaries
2. **Centralized Configuration**: Single source of truth for settings
3. **Modular Architecture**: Easy to extend and maintain
4. **Type Hints**: Better code documentation and IDE support
5. **Error Handling**: Graceful fallbacks and informative messages
6. **Documentation**: Comprehensive docstrings and README

## Security Notes

- Never commit `.env` file with API keys
- Use environment variables for sensitive data
- In production, restrict CORS origins
- Add authentication for API endpoints
- Validate and sanitize user inputs

## Development

### Running Individual Modules

```bash
# Generate CVs only
python -m src.data_generation.generate_cvs

# Process CVs only
python -m src.ingestion.rag_pipeline

# Start API only
python -m src.api.main
```

### Testing

```bash
# Test API endpoints
curl http://localhost:8001/health

# Test chat
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Who has Python experience?"}'
```

## Contributing

This is a technical task submission. For questions, please contact the project owner.

## Support

For issues or questions about this implementation, please refer to the technical task documentation.

---

**Built using OpenAI, LangChain, ChromaDB, and FastAPI**

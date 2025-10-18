// Tab content data
const tabContent = {
    overview: `
        <h2>System Overview</h2>
        <p>The AI-Powered CV Screener is a sophisticated RAG (Retrieval-Augmented Generation) system that enables natural language querying of candidate CVs. It combines semantic search with large language models to provide intelligent, context-aware responses about candidate qualifications.</p>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">30</div>
                <div class="stat-label">Candidate CVs</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">109</div>
                <div class="stat-label">Semantic Chunks</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">768</div>
                <div class="stat-label">Embedding Dimensions</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">5</div>
                <div class="stat-label">Retrieved Documents</div>
            </div>
        </div>

        <h3>Key Features</h3>
        <div class="card-grid">
            <div class="card">
                <div class="card-title">Modular Architecture</div>
                <ul class="feature-list">
                    <li>5 specialized modules for ingestion</li>
                    <li>Separation of concerns (single responsibility)</li>
                    <li>Independent testing of components</li>
                    <li>70+ comprehensive tests</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">Semantic Understanding</div>
                <ul class="feature-list">
                    <li>Intelligent section detection (Summary, Experience, Education, Skills)</li>
                    <li>Automatic candidate name extraction</li>
                    <li>Rich metadata for every chunk</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">Advanced Retrieval</div>
                <ul class="feature-list">
                    <li>MMR (Maximal Marginal Relevance) search</li>
                    <li>GTE-Base embeddings (768 dimensions)</li>
                    <li>Persistent ChromaDB storage</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">Natural Responses</div>
                <ul class="feature-list">
                    <li>Recruiter-style conversational tone</li>
                    <li>Always mentions candidate names</li>
                    <li>Source attribution for transparency</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">Production Ready</div>
                <ul class="feature-list">
                    <li>Docker containerization</li>
                    <li>Persistent data storage</li>
                    <li>RESTful API with FastAPI</li>
                    <li>Comprehensive test coverage</li>
                </ul>
            </div>
        </div>

        <h3>Chunk Distribution</h3>
        <table>
            <thead>
                <tr>
                    <th>Section Type</th>
                    <th>Number of Chunks</th>
                    <th>Percentage</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Education</td>
                    <td>47</td>
                    <td>43.1%</td>
                </tr>
                <tr>
                    <td>Professional Summary</td>
                    <td>32</td>
                    <td>29.4%</td>
                </tr>
                <tr>
                    <td>Work Experience</td>
                    <td>16</td>
                    <td>14.7%</td>
                </tr>
                <tr>
                    <td>Skills</td>
                    <td>9</td>
                    <td>8.3%</td>
                </tr>
                <tr>
                    <td>Other</td>
                    <td>5</td>
                    <td>4.6%</td>
                </tr>
            </tbody>
        </table>
    `,

    architecture: `
        <h2>System Architecture</h2>
        
        <div class="architecture-diagram">
            <pre>
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                      (src/frontend/index.html)                  │
│                                                                 │
│  - Modern chat interface with gradient design                   │
│  - Real-time question/answer display                            │
│  - Source attribution with candidate names                      │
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
└─────────────────┘         └─────────────────┘      └─────────────────┘
            </pre>
        </div>

        <h3>Architecture Layers</h3>
        <div class="card-grid">
            <div class="card">
                <div class="card-title">1. Presentation Layer</div>
                <p><strong>Frontend:</strong> Modern HTML/CSS/JS interface</p>
                <p><strong>Features:</strong> Chat UI, real-time updates, source display</p>
            </div>
            <div class="card">
                <div class="card-title">2. API Layer</div>
                <p><strong>Backend:</strong> FastAPI REST API</p>
                <p><strong>Features:</strong> Request handling, CORS, validation</p>
            </div>
            <div class="card">
                <div class="card-title">3. Business Logic</div>
                <p><strong>RAG Pipeline:</strong> LangChain orchestration</p>
                <p><strong>Features:</strong> Retrieval, context formatting, LLM calls</p>
            </div>
            <div class="card">
                <div class="card-title">4. Data Layer</div>
                <p><strong>Storage:</strong> ChromaDB vector database</p>
                <p><strong>Features:</strong> Persistent storage, similarity search</p>
            </div>
        </div>
    `,

    components: `
        <h2>System Components</h2>

        <h3>1. Configuration Layer</h3>
        <div class="info-box">
            <strong>Location:</strong> <code>src/config/settings.py</code><br>
            <strong>Purpose:</strong> Centralized configuration management
        </div>
        <pre><code>PROJECT_ROOT = /home/said/Documents/Labs/portfolio/rag-cv
DATA_DIR = data/
EMBEDDING_MODEL = thenlper/gte-base
OPENAI_MODEL = gpt-3.5-turbo
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
RETRIEVAL_K = 5</code></pre>

        <h3>2. Ingestion Pipeline - Modular Architecture</h3>
        <div class="info-box">
            <strong>Location:</strong> <code>src/ingestion/</code><br>
            <strong>Purpose:</strong> Modular components for CV processing and vector store creation
        </div>

        <div class="card-grid">
            <div class="card">
                <div class="card-title">embeddings.py</div>
                <p><strong>EmbeddingsManager</strong></p>
                <ul class="feature-list">
                    <li>Manages GTE-Base model (768 dims)</li>
                    <li>Device configuration (CPU/CUDA)</li>
                    <li>Embedding generation</li>
                    <li>Vector normalization</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">document_loader.py</div>
                <p><strong>CVDocumentLoader</strong></p>
                <ul class="feature-list">
                    <li>PDF loading and parsing</li>
                    <li>Candidate name extraction</li>
                    <li>Metadata enrichment</li>
                    <li>Error handling</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">document_splitter.py</div>
                <p><strong>SemanticDocumentSplitter</strong></p>
                <ul class="feature-list">
                    <li>Semantic chunking (800/150)</li>
                    <li>Section type detection</li>
                    <li>Metadata preservation</li>
                    <li>Optimized separators</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">vector_store.py</div>
                <p><strong>VectorStoreManager</strong></p>
                <ul class="feature-list">
                    <li>ChromaDB connection</li>
                    <li>Collection management</li>
                    <li>Similarity search (MMR)</li>
                    <li>Collection statistics</li>
                </ul>
            </div>

            <div class="card">
                <div class="card-title">rag_pipeline.py</div>
                <p><strong>CVRAGPipeline</strong></p>
                <ul class="feature-list">
                    <li>Main orchestrator</li>
                    <li>Component coordination</li>
                    <li>End-to-end pipeline</li>
                    <li>Backward compatibility</li>
                </ul>
            </div>
        </div>

        <div class="success-box">
            <strong>Semantic Section Detection:</strong><br>
            • <strong>Summary:</strong> professional summary, profile, objective<br>
            • <strong>Experience:</strong> work experience, employment history<br>
            • <strong>Education:</strong> degrees, universities, academic background<br>
            • <strong>Skills:</strong> technical skills, competencies<br>
            • <strong>Languages:</strong> language proficiencies
        </div>

        <div class="success-box">
            <strong>Benefits of Modular Design:</strong><br>
            - Separation of concerns (single responsibility)<br>
            - Independent testing of components<br>
            - Easy to maintain and extend<br>
            - Reusable components<br>
            - Professional code structure
        </div>

        <h3>3. API Endpoints</h3>
        <table>
            <thead>
                <tr>
                    <th>Endpoint</th>
                    <th>Method</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><code>/chat</code></td>
                    <td>POST</td>
                    <td>Process questions with RAG pipeline</td>
                </tr>
                <tr>
                    <td><code>/health</code></td>
                    <td>GET</td>
                    <td>Health check endpoint</td>
                </tr>
                <tr>
                    <td><code>/stats</code></td>
                    <td>GET</td>
                    <td>System statistics and metrics</td>
                </tr>
            </tbody>
        </table>

        <div class="success-box">
            <strong>Custom Document Formatting:</strong><br>
            Each retrieved document is formatted as:<br>
            <code>**Candidate Name** (section_type): content</code><br>
            This ensures the LLM always has access to candidate names.
        </div>
    `,

    dataflow: `
        <h2>Data Flow</h2>

        <h3>1. Ingestion Flow</h3>
        <div class="flow-step">
            <div class="flow-number">1</div>
            <div><strong>Load PDFs:</strong> Load all CV files from data/generated_cvs/</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">2</div>
            <div><strong>Extract Names:</strong> Extract candidate name from first line</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">3</div>
            <div><strong>Text Extraction:</strong> PyPDFLoader extracts text from PDFs</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">4</div>
            <div><strong>Semantic Chunking:</strong> Split into 1000-char chunks with 200 overlap</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">5</div>
            <div><strong>Section Detection:</strong> Classify chunks (summary/experience/education/skills)</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">6</div>
            <div><strong>Add Metadata:</strong> candidate_name, section_type, chunk_length</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">7</div>
            <div><strong>Generate Embeddings:</strong> GTE-Base creates 768-dim vectors</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">8</div>
            <div><strong>Store in ChromaDB:</strong> Persistent storage in ./data/chroma_db/</div>
        </div>

        <h3>2. Query Flow</h3>
        <div class="info-box">
            <strong>Example Query:</strong> "Who graduated from UPC?"
        </div>

        <div class="flow-step">
            <div class="flow-number">1</div>
            <div><strong>User Input:</strong> Question submitted via frontend</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">2</div>
            <div><strong>API Request:</strong> POST /chat to FastAPI backend</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">3</div>
            <div><strong>Embed Question:</strong> Convert to 768-dim vector using GTE-Base</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">4</div>
            <div><strong>MMR Search:</strong> Find top-5 relevant chunks (k=5, lambda=0.7)</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">5</div>
            <div><strong>Format Context:</strong> **Isabella Costa** (education): Bachelor CS from UPC...</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">6</div>
            <div><strong>LLM Processing:</strong> GPT-3.5-turbo generates answer with context</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">7</div>
            <div><strong>Return Response:</strong> Answer + source documents</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-step">
            <div class="flow-number">8</div>
            <div><strong>Display:</strong> Frontend shows answer with candidate names</div>
        </div>

        <div class="success-box">
            <strong>Result:</strong> "Isabella Costa graduated from UPC with a Bachelor's in Computer Science (2010-2014)"
        </div>
    `,

    technology: `
        <h2>Technology Stack</h2>

        <h3>Core Technologies</h3>
        <div class="card-grid">
            <div class="card">
                <div class="card-title">Python 3.12</div>
                <p>Primary programming language</p>
                <div class="tech-badge">FastAPI</div>
                <div class="tech-badge">LangChain</div>
                <div class="tech-badge">PyPDF</div>
            </div>

            <div class="card">
                <div class="card-title">AI/ML Models</div>
                <p>Embeddings and LLM</p>
                <div class="tech-badge">GTE-Base (768d)</div>
                <div class="tech-badge">GPT-3.5-turbo</div>
            </div>

            <div class="card">
                <div class="card-title">Vector Database</div>
                <p>Persistent storage</p>
                <div class="tech-badge">ChromaDB</div>
                <div class="tech-badge">Docker</div>
            </div>

            <div class="card">
                <div class="card-title">Frontend</div>
                <p>User interface</p>
                <div class="tech-badge">HTML5</div>
                <div class="tech-badge">CSS3</div>
                <div class="tech-badge">JavaScript</div>
            </div>
        </div>

        <h3>Why These Technologies?</h3>
        
        <h4>ChromaDB</h4>
        <ul class="feature-list">
            <li><strong>Local-first:</strong> Runs in Docker, no cloud dependencies</li>
            <li><strong>Lightweight:</strong> Easy to set up and manage</li>
            <li><strong>Python-native:</strong> Excellent LangChain integration</li>
            <li><strong>Persistent:</strong> Data survives container restarts</li>
        </ul>

        <h4>HuggingFace GTE-Base</h4>
        <ul class="feature-list">
            <li><strong>High Quality:</strong> Better semantic understanding than MiniLM</li>
            <li><strong>768 Dimensions:</strong> Rich vector representations</li>
            <li><strong>Efficient:</strong> ~220MB model size, reasonable for local use</li>
            <li><strong>Fast:</strong> Quick embedding generation on CPU</li>
            <li><strong>Local:</strong> No API costs, runs locally</li>
        </ul>

        <h4>OpenAI GPT-3.5-turbo</h4>
        <ul class="feature-list">
            <li><strong>Cost-effective:</strong> Cheapest OpenAI model</li>
            <li><strong>Fast:</strong> Low latency responses</li>
            <li><strong>Capable:</strong> Sufficient for CV screening</li>
            <li><strong>Reliable:</strong> Production-ready</li>
        </ul>

        <h4>LangChain</h4>
        <ul class="feature-list">
            <li><strong>Abstraction:</strong> Simplifies RAG implementation</li>
            <li><strong>Flexibility:</strong> Easy to swap components</li>
            <li><strong>Integration:</strong> Works with all major LLMs/vector stores</li>
            <li><strong>Community:</strong> Well-documented and maintained</li>
        </ul>
    `,

    deployment: `
        <h2>Deployment Guide</h2>

        <h3>Local Development Setup</h3>
        
        <div class="info-box">
            <strong>Prerequisites:</strong><br>
            • Python 3.12+<br>
            • Docker & Docker Compose<br>
            • OpenAI API Key
        </div>

        <h4>1. Install Dependencies</h4>
        <div class="command-block">$ make install</div>
        <p>Installs all Python dependencies from requirements.txt</p>

        <h4>2. Start ChromaDB</h4>
        <div class="command-block">$ make start-docker</div>
        <p>Starts ChromaDB container on port 8000 with persistent storage</p>

        <h4>3. Generate CVs (Optional)</h4>
        <div class="command-block">$ make generate-cvs</div>
        <p>Generates 30 synthetic CVs using OpenAI GPT-3.5-turbo</p>

        <h4>4. Process CVs</h4>
        <div class="command-block">$ make process-cvs</div>
        <p>Processes CVs, creates embeddings, and stores in ChromaDB</p>

        <h4>5. Start Backend</h4>
        <div class="command-block">$ make start-backend</div>
        <p>Starts FastAPI backend on port 8001</p>

        <h4>6. Open Frontend</h4>
        <div class="command-block">$ make start-frontend</div>
        <p>Opens the chat interface in your browser</p>

        <h3>Docker Configuration</h3>
        <pre><code>services:
  chromadb:
    image: chromadb/chroma:latest
    container_name: cv_screener_chromadb
    ports:
      - "8000:8000"
    volumes:
      - ./data/chroma_db:/chroma/chroma
    environment:
      - IS_PERSISTENT=TRUE
      - PERSIST_DIRECTORY=/chroma/chroma
      - ANONYMIZED_TELEMETRY=FALSE
    command: ["run", "--path", "/chroma/chroma", "--host", "0.0.0.0", "--port", "8000"]
    restart: unless-stopped</code></pre>

        <h3>Environment Variables</h3>
        <div class="info-box">
            Create a <code>.env</code> file in the project root:
        </div>
        <pre><code>OPENAI_API_KEY=your_openai_api_key_here</code></pre>

        <h3>Available Commands</h3>
        <table>
            <thead>
                <tr>
                    <th>Command</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><code>make install</code></td>
                    <td>Install Python dependencies</td>
                </tr>
                <tr>
                    <td><code>make start-docker</code></td>
                    <td>Start ChromaDB container</td>
                </tr>
                <tr>
                    <td><code>make generate-cvs</code></td>
                    <td>Generate 30 CVs using OpenAI</td>
                </tr>
                <tr>
                    <td><code>make process-cvs</code></td>
                    <td>Process CVs and create vector store</td>
                </tr>
                <tr>
                    <td><code>make start-backend</code></td>
                    <td>Start FastAPI backend</td>
                </tr>
                <tr>
                    <td><code>make start-frontend</code></td>
                    <td>Open frontend in browser</td>
                </tr>
                <tr>
                    <td><code>make stop</code></td>
                    <td>Stop Docker containers</td>
                </tr>
                <tr>
                    <td><code>make clean</code></td>
                    <td>Clean generated files</td>
                </tr>
            </tbody>
        </table>

        <h3>System Requirements</h3>
        <div class="card-grid">
            <div class="card">
                <div class="card-title">Hardware</div>
                <ul class="feature-list">
                    <li>CPU: 2+ cores recommended</li>
                    <li>RAM: 4GB minimum, 8GB recommended</li>
                    <li>Disk: 2GB free space</li>
                </ul>
            </div>
            <div class="card">
                <div class="card-title">Docker</div>
                <ul class="feature-list">
                    <li>Docker Engine 20.10+</li>
                    <li>Docker Compose 1.29+</li>
                    <li>Port 8000 available</li>
                </ul>
            </div>
            <div class="card">
                <div class="card-title">API Keys</div>
                <ul class="feature-list">
                    <li>OpenAI API key (for LLM)</li>
                    <li>OpenAI API key (for CV generation)</li>
                </ul>
            </div>
        </div>
    `
};

// Tab switching function
function showTab(tabName) {
    // Update tab buttons
    const tabs = document.querySelectorAll('.nav-tab');
    tabs.forEach(tab => tab.classList.remove('active'));
    event.target.classList.add('active');

    // Update content
    const contentArea = document.getElementById('content-area');
    contentArea.innerHTML = tabContent[tabName];
    contentArea.classList.add('active');
}

// Initialize with overview tab
document.addEventListener('DOMContentLoaded', () => {
    showTab('overview');
});

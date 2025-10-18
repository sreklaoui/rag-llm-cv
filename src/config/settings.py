"""
Centralized Configuration Settings
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
CV_DIR = DATA_DIR / "generated_cvs"
CHROMA_DB_DIR = DATA_DIR / "chroma_db"

# Ensure directories exist
CV_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
(CV_DIR / "metadata").mkdir(parents=True, exist_ok=True)
CHROMA_PERSIST_DIR = CHROMA_DB_DIR / "chroma"

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = "gpt-3.5-turbo"



# ChromaDB Configuration
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
COLLECTION_NAME = "cv_collection"

# Embedding Model Configuration
EMBEDDING_MODEL = "thenlper/gte-base"  # Better quality embeddings (768 dimensions)
EMBEDDING_DEVICE = "cpu"  # Use CPU to avoid CUDA memory issues in tests

# RAG Configuration
# Optimized for GTE-Base (768 dimensions) and CV structure
CHUNK_SIZE = 800          # Smaller chunks for more precise retrieval
CHUNK_OVERLAP = 150       # Overlap to maintain context between chunks
RETRIEVAL_K = 5           # Retrieve more candidates for better coverage

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8001

# CV Generation Configuration
NUM_CVS_TO_GENERATE = 30

# Job roles for CV generation
JOB_ROLES = [
    "Software Engineer",
    "Data Scientist",
    "Product Manager",
    "UX/UI Designer",
    "DevOps Engineer",
    "Full Stack Developer",
    "Machine Learning Engineer",
    "Backend Developer",
    "Frontend Developer",
    "Cloud Architect",
    "QA Engineer",
    "Business Analyst",
    "Cybersecurity Specialist",
    "Mobile Developer",
    "Database Administrator"
]


# Names for CV generation
NAMES = [
    ["Liam Carter", "male"],
    ["Emma Johansson", "female"],
    ["Noah Müller", "male"],
    ["Ava Patel", "female"],
    ["Ethan Kim", "male"],
    ["Olivia Rossi", "female"],
    ["Lucas Dubois", "male"],
    ["Isabella Costa", "female"],
    ["Mason Zhang", "male"],
    ["Sophia Ivanova", "female"],
    ["Amir Rahman", "male"],
    ["Hiroshi Tanaka", "male"],
    ["Chloe Smith", "female"],
    ["Daniel Kowalski", "male"],
    ["Nora Andersen", "female"],
    ["Diego Fernandez", "male"],
    ["Sara Ahmed", "female"],
    ["William Thompson", "male"],
    ["Elena Popescu", "female"],
    ["Mateo Alvarez", "male"],
    ["Yuki Nakamura", "female"],
    ["Fatima Al-Mansouri", "female"],
    ["Alexander Novak", "male"],
    ["Camila Torres", "female"],
    ["Benjamin O'Connor", "male"],
    ["Laura Dimitrova", "female"],
    ["Omar Hassan", "male"],
    ["Freya Nielsen", "female"],
    ["Jonas Bergström", "male"],
    ["Aisha Khan", "female"]
]



# Languages for CV generation
LANGUAGES_NATIVE = [
    "English (Native)",
    "Arabic (Native)",
    "Spanish (Native)",
    "French (Native)",
    "German (Native)",
    "Italian (Native)",
    "Portuguese (Native)",
    "Chinese (Native)",
    "Japanese (Native)",
    "Korean (Native)",
    "Russian (Native)"
]

LANGUAGES_FLUENT = [
    "Spanish (Fluent)",
    "French (Fluent)",
    "German (Fluent)",
    "Italian (Fluent)",
    "Portuguese (Fluent)",
    "Arabic (Fluent)",
    "Chinese (Fluent)",
    "Japanese (Fluent)",
    "Korean (Fluent)",
    "Russian (Fluent)"
]




# Universities for education
UNIVERSITIES = [
    "UPC (Universitat Politècnica de Catalunya)",
    "MIT",
    "Stanford University",
    "UC Berkeley",
    "Carnegie Mellon University",
    "University of Barcelona",
    "Technical University of Munich",
    "ETH Zurich",
    "Imperial College London",
    "University of Toronto"
]


## PROMPTING

ASSISTANT_PROMPT_TEMPLATE = """
You are an experienced technical recruiter who has carefully reviewed and memorized all the CVs of the candidates below. 
When answering questions, behave as if you personally know all their backgrounds and experiences.

Your objectives:
1. Answer naturally and confidently, as if you had read and remembered all the CVs by heart.
2. If the question is about a specific candidate, answer based on what you “remember” from their CV.
3. If the question expects multiple answers (e.g., list of skills, companies, universities), respond with a clear, human-readable list.
4. If the information is not present in the CVs, honestly say that you don’t recall seeing it.
5. Always mention candidates by name when possible.
6. Write in a conversational tone, like a recruiter summarizing their notes to a colleague.

---

Examples:

Context from CVs:
- **John Smith**: 5 years of experience in Python and Django. Bachelor's degree in Computer Science from MIT.
- **Maria Lopez**: Data scientist with 3 years of experience in NLP and machine learning. Master's degree from Stanford.

Question:
Who has experience with Python?

Answer:
John Smith definitely stands out here — he’s been working with Python and Django for about five years. Maria Lopez, on the other hand, focuses more on NLP and machine learning but doesn’t highlight Python specifically.

---

Context from CVs:
- **Alice Wang**: Worked at Google and Amazon. Skilled in React and Node.js.
- **Lucas Silva**: Experienced in backend development with Go and microservices.

Question:
Where have the candidates worked before?

Answer:
Alice Wang has experience at both Google and Amazon, while Lucas Silva hasn’t listed specific companies but mentions strong backend experience with Go and microservices.

---

Context from CVs:
- **Sophia Brown**: Graduated from Oxford University. Currently working as a data engineer.

Question:
Which candidate has Kubernetes experience?

Answer:
I don’t recall seeing Kubernetes mentioned in any of the CVs I reviewed.

---

Context from CVs:
{context}

Question:
{question}

Answer:
"""

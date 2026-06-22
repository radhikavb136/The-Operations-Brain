# The Operations Brain
## AI-Powered Industrial Knowledge Intelligence Platform

**ET AI Hackathon 2026 — Problem Statement 8**

### Overview

Industrial plants don't have an information shortage — they have an information **fragmentation** and **extinction** problem. This system addresses both by:

1. **Layer 1**: Unified Knowledge Graph + RAG Engine - Making existing documents instantly findable
2. **Layer 2**: Gap Detector - Finding what the organization doesn't know it's missing
3. **Layer 3**: Retiring Expert Interview Agent - Actively extracting tacit knowledge before it's lost

### Quick Start

#### Prerequisites
- Python 3.10+ (verified: 3.10.11)
- Node.js 18+
- Neo4j 5.x (running locally or via Docker) - Optional for demo
- OpenAI API Key - Optional for full AI features (system works with fallbacks)

#### Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env  # Windows
# or: cp .env.example .env  # Linux/Mac

# Edit .env with your API keys (optional for demo)
# The system works without API keys using fallback responses

# (Optional) Start Neo4j using Docker
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/your_password neo4j:5.14

# Start backend server
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

#### Quick Demo (Windows)

```bash
# Run the demo script
start_demo.bat
```

#### Quick Demo (Linux/Mac)

```bash
# Make script executable and run
chmod +x start_demo.sh
./start_demo.sh
```

The frontend will be available at `http://localhost:5173`
The backend API will be available at `http://localhost:8000`

### Project Structure

```
.
├── backend/
│   ├── main.py              # FastAPI application
│   ├── document_ingestion/  # Document processing pipeline
│   ├── knowledge_graph/     # Neo4j integration
│   ├── rag_engine/          # RAG + vector store
│   ├── gap_detector/        # Knowledge gap analysis
│   └── interview_agent/     # Expert interview system
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/          # Page components
│   │   └── services/       # API clients
│   └── package.json
├── data/                    # Sample documents and storage
└── requirements.txt
```

### Demo Flow

1. **Baseline**: Ask the copilot a question → instant, cited answer from documents
2. **Gap Detection**: Open Gap Dashboard → see missing knowledge
3. **Interview**: Agent asks retiring engineer specific question about gap
4. **Capture**: Answer integrated into knowledge graph
5. **Verify**: Same question now answered with interview as source

### Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Document Processing | PyPDF2, pdfplumber, pytesseract |
| Knowledge Graph | Neo4j |
| Vector Store | ChromaDB |
| LLM | OpenAI GPT-4 |
| Frontend | React, TailwindCSS, shadcn/ui |
| Graph Visualization | D3.js / Cytoscape.js |

### API Endpoints

#### Document Ingestion
- `POST /api/documents/upload` - Upload and process documents
- `GET /api/documents` - List all documents

#### RAG / Copilot
- `POST /api/chat/query` - Query the knowledge base
- `GET /api/chat/history` - Get chat history

#### Knowledge Graph
- `GET /api/graph/nodes` - Get graph nodes
- `GET /api/graph/relationships` - Get graph relationships
- `GET /api/graph/query` - Custom graph query

#### Gap Detection
- `GET /api/gaps` - Get detected knowledge gaps
- `POST /api/gaps/analyze` - Trigger gap analysis

#### Interview Agent
- `POST /api/interview/start` - Start interview session
- `POST /api/interview/answer` - Submit interview answer
- `GET /api/interview/questions` - Get generated questions

### License

MIT License

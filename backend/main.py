from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="The Operations Brain", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from document_ingestion.router import router as doc_router
from knowledge_graph.router import router as graph_router
from rag_engine.router import router as rag_router
from gap_detector.router import router as gap_router
from interview_agent.router import router as interview_router

# Include routers
app.include_router(doc_router, prefix="/api/documents", tags=["documents"])
app.include_router(graph_router, prefix="/api/graph", tags=["graph"])
app.include_router(rag_router, prefix="/api/chat", tags=["chat"])
app.include_router(gap_router, prefix="/api/gaps", tags=["gaps"])
app.include_router(interview_router, prefix="/api/interview", tags=["interview"])

@app.get("/")
async def root():
    return {
        "message": "The Operations Brain - AI-Powered Industrial Knowledge Intelligence Platform",
        "version": "1.0.0",
        "layers": {
            "layer1": "Unified Knowledge Graph + RAG Engine",
            "layer2": "Gap Detector",
            "layer3": "Retiring Expert Interview Agent"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

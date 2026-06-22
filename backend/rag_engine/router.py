from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
from .vector_store import VectorStoreManager
from .copilot import ConversationalCopilot

router = APIRouter()
vector_store = VectorStoreManager()
copilot = ConversationalCopilot()

# Chat history storage (in-memory for demo)
chat_history = []

class QueryRequest(BaseModel):
    query: str
    use_rag: bool = True

class QueryResponse(BaseModel):
    answer: str
    citations: List[Dict[str, Any]]
    source_count: int
    has_context: bool

@router.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """Query the knowledge base with RAG"""
    try:
        # Search vector store
        context_docs = []
        if request.use_rag:
            context_docs = vector_store.search(request.query, n_results=5)
        
        # Generate answer
        response = copilot.generate_answer(request.query, context_docs)
        
        # Store in history
        chat_history.append({
            "query": request.query,
            "answer": response["answer"],
            "citations": response["citations"],
            "timestamp": datetime.now().isoformat()
        })
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_chat_history():
    """Get chat history"""
    return {"history": chat_history}

@router.delete("/history")
async def clear_chat_history():
    """Clear chat history"""
    chat_history.clear()
    return {"status": "success", "message": "History cleared"}

@router.post("/index")
async def index_documents():
    """Index all processed documents into vector store"""
    try:
        from document_ingestion.router import documents_store
        
        if not documents_store:
            return {"status": "error", "message": "No documents to index"}
        
        # Prepare documents for indexing
        docs_to_index = []
        for doc in documents_store:
            docs_to_index.append({
                "id": str(doc["id"]),
                "text": doc["text"],
                "filename": doc["filename"],
                "file_type": doc["file_type"],
                "entities": doc["entities"]
            })
        
        result = vector_store.add_documents(docs_to_index)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_vector_store_stats():
    """Get vector store statistics"""
    try:
        stats = vector_store.get_collection_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

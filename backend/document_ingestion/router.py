from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
from .processor import DocumentProcessor

router = APIRouter()
processor = DocumentProcessor()

# In-memory storage for demo (replace with database in production)
documents_store = []

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        # Read file content
        content = await file.read()
        
        # Save file
        file_path = processor.save_uploaded_file(content, file.filename)
        
        # Process document
        result = processor.process_document(file_path, file.filename)
        
        # Store result
        result["id"] = len(documents_store) + 1
        documents_store.append(result)
        
        return {
            "status": "success",
            "document": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def list_documents():
    """List all processed documents"""
    return {
        "count": len(documents_store),
        "documents": documents_store
    }

@router.get("/{document_id}")
async def get_document(document_id: int):
    """Get a specific document by ID"""
    if document_id < 1 or document_id > len(documents_store):
        raise HTTPException(status_code=404, detail="Document not found")
    return documents_store[document_id - 1]

@router.delete("/{document_id}")
async def delete_document(document_id: int):
    """Delete a document"""
    if document_id < 1 or document_id > len(documents_store):
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc = documents_store[document_id - 1]
    
    # Delete file from disk
    if os.path.exists(doc["file_path"]):
        os.remove(doc["file_path"])
    
    # Remove from store
    documents_store.pop(document_id - 1)
    
    return {"status": "success", "message": "Document deleted"}

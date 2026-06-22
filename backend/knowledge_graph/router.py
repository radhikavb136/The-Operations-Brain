from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from .graph_manager import KnowledgeGraphManager

router = APIRouter()
graph_manager = KnowledgeGraphManager()

@router.on_event("startup")
async def startup():
    """Initialize graph connection on startup"""
    graph_manager.connect()
    graph_manager.create_constraints()

@router.get("/nodes")
async def get_nodes():
    """Get all nodes in the knowledge graph"""
    try:
        nodes = graph_manager.get_all_nodes()
        return {"nodes": nodes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/relationships")
async def get_relationships():
    """Get all relationships in the knowledge graph"""
    try:
        relationships = graph_manager.get_all_relationships()
        return {"relationships": relationships}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/equipment")
async def add_equipment(tag: str, equipment_type: str, description: str = ""):
    """Add equipment to the graph"""
    try:
        result = graph_manager.add_equipment(tag, equipment_type, description)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/document")
async def add_document(doc_id: str, filename: str, doc_type: str, text: str):
    """Add document to the graph"""
    try:
        result = graph_manager.add_document(doc_id, filename, doc_type, text)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/person")
async def add_person(name: str, role: str = ""):
    """Add person to the graph"""
    try:
        result = graph_manager.add_person(name, role)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/failure")
async def add_failure_event(event_id: str, equipment_tag: str, date: str, description: str):
    """Add failure event to the graph"""
    try:
        result = graph_manager.add_failure_event(event_id, equipment_tag, date, description)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/link/document-equipment")
async def link_document_equipment(doc_id: str, equipment_tag: str):
    """Link document to equipment"""
    try:
        result = graph_manager.link_document_to_equipment(doc_id, equipment_tag)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/interview/knowledge")
async def add_interview_knowledge(interview_id: str, person_name: str, question: str, answer: str, confidence: str):
    """Add knowledge from interview"""
    try:
        result = graph_manager.add_interview_knowledge(interview_id, person_name, question, answer, confidence)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/{search_term}")
async def search_graph(search_term: str):
    """Search the knowledge graph"""
    try:
        results = graph_manager.search_graph(search_term)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

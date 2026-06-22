from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from .analyzer import GapAnalyzer
from document_ingestion.router import documents_store

router = APIRouter()
analyzer = GapAnalyzer()

# Sample failure events for demo
sample_failure_events = [
    {"equipment_tag": "P-104", "failure_mode": "seal failure", "date": "2024-01-15"},
    {"equipment_tag": "P-104", "failure_mode": "seal failure", "date": "2024-03-20"},
    {"equipment_tag": "P-104", "failure_mode": "seal failure", "date": "2024-06-10"},
    {"equipment_tag": "M-201", "failure_mode": "overheat", "date": "2024-02-01"},
    {"equipment_tag": "V-301", "failure_mode": "leak", "date": "2024-04-15"},
]

@router.get("/")
async def get_gaps():
    """Get all detected knowledge gaps"""
    try:
        gaps = analyzer.gaps
        return {"gaps": gaps, "count": len(gaps)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/top")
async def get_top_gaps(limit: int = 10):
    """Get top knowledge gaps by priority"""
    try:
        top_gaps = analyzer.get_top_gaps(limit)
        return {"gaps": top_gaps, "count": len(top_gaps)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze")
async def analyze_gaps():
    """Trigger gap analysis on current documents"""
    try:
        gaps = analyzer.run_full_analysis(documents_store, sample_failure_events)
        return {"status": "success", "gaps": gaps, "count": len(gaps)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/question/{gap_index}")
async def generate_question(gap_index: int):
    """Generate an interview question for a specific gap"""
    try:
        gaps = analyzer.gaps
        if gap_index < 0 or gap_index >= len(gaps):
            raise HTTPException(status_code=404, detail="Gap not found")
        
        question = analyzer.generate_interview_question(gaps[gap_index])
        return {"gap": gaps[gap_index], "question": question}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_gap_stats():
    """Get statistics about detected gaps"""
    try:
        gaps = analyzer.gaps
        
        stats = {
            "total_gaps": len(gaps),
            "by_type": {},
            "by_severity": {"high": 0, "medium": 0, "low": 0}
        }
        
        for gap in gaps:
            gap_type = gap.get("type", "unknown")
            severity = gap.get("severity", "low")
            
            stats["by_type"][gap_type] = stats["by_type"].get(gap_type, 0) + 1
            if severity in stats["by_severity"]:
                stats["by_severity"][severity] += 1
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

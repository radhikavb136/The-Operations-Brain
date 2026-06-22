from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from .agent import InterviewAgent
from knowledge_graph.graph_manager import KnowledgeGraphManager

router = APIRouter()
agent = InterviewAgent()
graph_manager = KnowledgeGraphManager()

class InterviewStartRequest(BaseModel):
    expert_name: str
    gap: Dict[str, Any]

class AnswerSubmitRequest(BaseModel):
    session_id: str
    question: str
    answer: str
    confidence: str = "medium"

@router.post("/start")
async def start_interview(request: InterviewStartRequest):
    """Start a new interview session"""
    try:
        session_id = agent.start_interview_session(request.expert_name, request.gap)
        session = agent.get_session(session_id)
        
        # Generate initial question
        from gap_detector.analyzer import GapAnalyzer
        analyzer = GapAnalyzer()
        initial_question = analyzer.generate_interview_question(request.gap)
        
        return {
            "session_id": session_id,
            "expert_name": request.expert_name,
            "initial_question": initial_question,
            "gap": request.gap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/answer")
async def submit_answer(request: AnswerSubmitRequest):
    """Submit an answer and structure it for knowledge capture"""
    try:
        session = agent.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Structure the answer
        structured_answer = agent.structure_answer(request.answer, request.question)
        
        # Add to session
        session["answers_received"].append(structured_answer)
        session["questions_asked"].append(request.question)
        
        # Integrate into knowledge graph
        interview_id = f"{request.session_id}_q{len(session['answers_received'])}"
        graph_manager.add_interview_knowledge(
            interview_id=interview_id,
            person_name=session["expert_name"],
            question=request.question,
            answer=request.answer,
            confidence=request.confidence
        )
        
        # Generate follow-up question
        followup = agent.generate_followup_question(request.session_id, request.answer)
        
        return {
            "status": "success",
            "structured_answer": structured_answer,
            "followup_question": followup,
            "interview_id": interview_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Get interview session details"""
    try:
        session = agent.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/session/{session_id}/end")
async def end_session(session_id: str):
    """End an interview session"""
    try:
        session = agent.end_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return {"status": "success", "session": session}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions")
async def get_all_sessions():
    """Get all interview sessions"""
    try:
        sessions = agent.get_all_sessions()
        return {"sessions": sessions, "count": len(sessions)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/questions")
async def get_sample_questions():
    """Get sample interview questions for different gap types"""
    return {
        "missing_root_cause": "Pump P-104 failed three times in 2024 with no documented root cause on file. What do you recall about what actually caused these failures?",
        "missing_procedure": "Equipment M-201 is frequently referenced in work orders but has no documented procedures. Can you describe the standard operating procedure for this equipment?",
        "retiring_personnel": "John Smith hasn't been active in recent documentation. What critical operational knowledge might be at risk of being lost?",
        "recurring_pattern": "Equipment V-301 has recurring leak issues. What's the actual root cause that hasn't been documented?"
    }

from typing import List, Dict, Any
import openai
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class InterviewAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
        self.interview_sessions = {}
    
    def start_interview_session(self, expert_name: str, gap: Dict[str, Any]) -> str:
        """Start a new interview session"""
        session_id = f"interview_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        session = {
            "id": session_id,
            "expert_name": expert_name,
            "gap": gap,
            "questions_asked": [],
            "answers_received": [],
            "status": "active",
            "started_at": datetime.now().isoformat()
        }
        
        self.interview_sessions[session_id] = session
        return session_id
    
    def generate_followup_question(self, session_id: str, previous_answer: str) -> str:
        """Generate a follow-up question based on previous answer"""
        session = self.interview_sessions.get(session_id)
        if not session:
            return "Session not found"
        
        gap = session["gap"]
        gap_type = gap.get("type", "")
        
        # Simple follow-up logic (can be enhanced with LLM)
        if gap_type == "missing_root_cause":
            return "Can you provide more specific details about the conditions that led to this failure?"
        elif gap_type == "missing_procedure":
            return "What are the key steps in this procedure that should be documented?"
        elif gap_type == "retiring_personnel":
            return "What specific knowledge or experience would be most valuable to capture?"
        else:
            return "Is there anything else about this topic that should be documented?"
    
    def structure_answer(self, answer: str, question: str) -> Dict[str, Any]:
        """Structure the answer for knowledge graph integration"""
        structured = {
            "raw_answer": answer,
            "question": question,
            "key_points": self._extract_key_points(answer),
            "equipment_mentions": self._extract_equipment_mentions(answer),
            "confidence": "medium",  # Default, can be self-reported
            "structured_at": datetime.now().isoformat()
        }
        return structured
    
    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from answer"""
        # Simple sentence-based extraction
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        return sentences[:5]  # Return first 5 sentences as key points
    
    def _extract_equipment_mentions(self, text: str) -> List[str]:
        """Extract equipment tags from answer"""
        import re
        pattern = r'\b[A-Z]{1,2}-\d{3,4}\b'
        return re.findall(pattern, text)
    
    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Get interview session details"""
        return self.interview_sessions.get(session_id)
    
    def end_session(self, session_id: str) -> Dict[str, Any]:
        """End an interview session"""
        session = self.interview_sessions.get(session_id)
        if session:
            session["status"] = "completed"
            session["ended_at"] = datetime.now().isoformat()
        return session
    
    def get_all_sessions(self) -> List[Dict[str, Any]]:
        """Get all interview sessions"""
        return list(self.interview_sessions.values())

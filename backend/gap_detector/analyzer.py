from typing import List, Dict, Any
from datetime import datetime, timedelta
import re

class GapAnalyzer:
    def __init__(self):
        self.gaps = []
    
    def analyze_equipment_gaps(self, failure_events: List[Dict], documents: List[Dict]) -> List[Dict]:
        """Find equipment with failures but no documented root cause"""
        gaps = []
        
        # Group failures by equipment
        equipment_failures = {}
        for event in failure_events:
            tag = event.get("equipment_tag", "")
            if tag:
                if tag not in equipment_failures:
                    equipment_failures[tag] = []
                equipment_failures[tag].append(event)
        
        # Check for missing root causes
        for tag, failures in equipment_failures.items():
            has_root_cause = any(f.get("root_cause") for f in failures)
            if not has_root_cause and len(failures) >= 2:
                gaps.append({
                    "type": "missing_root_cause",
                    "severity": "high",
                    "equipment_tag": tag,
                    "failure_count": len(failures),
                    "description": f"Equipment {tag} has {len(failures)} failures with no documented root cause",
                    "priority_score": 90
                })
        
        return gaps
    
    def analyze_missing_procedures(self, work_orders: List[Dict], procedures: List[Dict]) -> List[Dict]:
        """Find procedures referenced but not documented"""
        gaps = []
        
        # Extract equipment from work orders
        referenced_equipment = set()
        for wo in work_orders:
            entities = wo.get("entities", {})
            for tag in entities.get("equipment_tags", []):
                referenced_equipment.add(tag)
        
        # Check which equipment have procedures
        equipment_with_procedures = set()
        for proc in procedures:
            entities = proc.get("entities", {})
            for tag in entities.get("equipment_tags", []):
                equipment_with_procedures.add(tag)
        
        # Find gaps
        missing = referenced_equipment - equipment_with_procedures
        for tag in missing:
            gaps.append({
                "type": "missing_procedure",
                "severity": "medium",
                "equipment_tag": tag,
                "description": f"Equipment {tag} is referenced in work orders but has no documented procedures",
                "priority_score": 70
            })
        
        return gaps
    
    def analyze_retiring_personnel(self, documents: List[Dict]) -> List[Dict]:
        """Find personnel who may have left/retired"""
        gaps = []
        
        # Track personnel mentions over time
        personnel_timeline = {}
        
        for doc in documents:
            entities = doc.get("entities", {})
            for person in entities.get("personnel", []):
                if person not in personnel_timeline:
                    personnel_timeline[person] = []
                personnel_timeline[person].append(doc.get("processed_at", ""))
        
        # Identify personnel not in recent documents
        cutoff_date = datetime.now() - timedelta(days=365)
        for person, dates in personnel_timeline.items():
            if dates:
                last_date = datetime.fromisoformat(dates[-1].replace('Z', '+00:00'))
                if last_date < cutoff_date:
                    gaps.append({
                        "type": "retiring_personnel",
                        "severity": "high",
                        "person_name": person,
                        "last_seen": dates[-1],
                        "description": f"{person} hasn't appeared in documents for over a year - potential knowledge loss risk",
                        "priority_score": 85
                    })
        
        return gaps
    
    def analyze_recurring_patterns(self, failure_events: List[Dict]) -> List[Dict]:
        """Find recurring failure patterns without root cause analysis"""
        gaps = []
        
        # Group by equipment and failure mode
        patterns = {}
        for event in failure_events:
            tag = event.get("equipment_tag", "")
            mode = event.get("failure_mode", "unknown")
            key = f"{tag}:{mode}"
            
            if key not in patterns:
                patterns[key] = []
            patterns[key].append(event)
        
        # Find recurring patterns
        for key, events in patterns.items():
            if len(events) >= 3:
                tag, mode = key.split(":")
                has_analysis = any(e.get("root_cause_analysis") for e in events)
                if not has_analysis:
                    gaps.append({
                        "type": "recurring_pattern",
                        "severity": "high",
                        "equipment_tag": tag,
                        "failure_mode": mode,
                        "occurrence_count": len(events),
                        "description": f"Recurring {mode} on {tag} ({len(events)} times) without formal root cause analysis",
                        "priority_score": 80
                    })
        
        return gaps
    
    def run_full_analysis(self, documents: List[Dict], failure_events: List[Dict] = None) -> List[Dict]:
        """Run complete gap analysis"""
        all_gaps = []
        
        # Separate document types
        work_orders = [d for d in documents if "work order" in d.get("filename", "").lower()]
        procedures = [d for d in documents if "procedure" in d.get("filename", "").lower()]
        
        # Run all analyses
        all_gaps.extend(self.analyze_equipment_gaps(failure_events or [], documents))
        all_gaps.extend(self.analyze_missing_procedures(work_orders, procedures))
        all_gaps.extend(self.analyze_retiring_personnel(documents))
        
        if failure_events:
            all_gaps.extend(self.analyze_recurring_patterns(failure_events))
        
        # Sort by priority score
        all_gaps.sort(key=lambda x: x.get("priority_score", 0), reverse=True)
        
        self.gaps = all_gaps
        return all_gaps
    
    def get_top_gaps(self, limit: int = 10) -> List[Dict]:
        """Get top N gaps by priority"""
        return sorted(self.gaps, key=lambda x: x.get("priority_score", 0), reverse=True)[:limit]
    
    def generate_interview_question(self, gap: Dict) -> str:
        """Generate a specific interview question for a gap"""
        gap_type = gap.get("type", "")
        
        if gap_type == "missing_root_cause":
            tag = gap.get("equipment_tag", "")
            count = gap.get("failure_count", 0)
            return f"Pump {tag} failed {count} times with no documented root cause on file. What do you recall about what actually caused these failures?"
        
        elif gap_type == "missing_procedure":
            tag = gap.get("equipment_tag", "")
            return f"Equipment {tag} is frequently referenced in work orders but has no documented procedures. Can you describe the standard operating procedure for this equipment?"
        
        elif gap_type == "retiring_personnel":
            person = gap.get("person_name", "")
            return f"{person} hasn't been active in recent documentation. What critical operational knowledge might be at risk of being lost?"
        
        elif gap_type == "recurring_pattern":
            tag = gap.get("equipment_tag", "")
            mode = gap.get("failure_mode", "")
            return f"Equipment {tag} has recurring {mode} issues. What's the actual root cause that hasn't been documented?"
        
        else:
            return "What critical operational knowledge do you think is missing from our documentation?"

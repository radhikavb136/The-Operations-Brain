from neo4j import GraphDatabase
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class KnowledgeGraphManager:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = os.getenv("NEO4J_USER", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = None
        
    def connect(self):
        """Connect to Neo4j database"""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            print("Connected to Neo4j successfully")
            return True
        except Exception as e:
            print(f"Failed to connect to Neo4j: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.driver:
            self.driver.close()
    
    def execute_query(self, query: str, parameters: Dict = None) -> List[Dict]:
        """Execute a Cypher query"""
        if not self.driver:
            if not self.connect():
                return []
        
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                return [record.data() for record in result]
        except Exception as e:
            print(f"Query execution error: {e}")
            return []
    
    def create_constraints(self):
        """Create unique constraints for nodes"""
        constraints = [
            "CREATE CONSTRAINT equipment_tag_unique IF NOT EXISTS FOR (e:Equipment) REQUIRE e.tag IS UNIQUE",
            "CREATE CONSTRAINT document_id_unique IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE",
            "CREATE CONSTRAINT person_name_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE"
        ]
        
        for constraint in constraints:
            self.execute_query(constraint)
    
    def add_equipment(self, tag: str, equipment_type: str, description: str = ""):
        """Add an equipment node"""
        query = """
        MERGE (e:Equipment {tag: $tag})
        SET e.type = $type, e.description = $description, e.created_at = datetime()
        RETURN e
        """
        return self.execute_query(query, {"tag": tag, "type": equipment_type, "description": description})
    
    def add_document(self, doc_id: str, filename: str, doc_type: str, text: str):
        """Add a document node"""
        query = """
        CREATE (d:Document {id: $id, filename: $filename, type: $type, text: $text, created_at: datetime()})
        RETURN d
        """
        return self.execute_query(query, {"id": doc_id, "filename": filename, "type": doc_type, "text": text})
    
    def add_person(self, name: str, role: str = ""):
        """Add a person node"""
        query = """
        MERGE (p:Person {name: $name})
        SET p.role = $role, p.created_at = datetime()
        RETURN p
        """
        return self.execute_query(query, {"name": name, "role": role})
    
    def add_failure_event(self, event_id: str, equipment_tag: str, date: str, description: str):
        """Add a failure event node"""
        query = """
        MATCH (e:Equipment {tag: $equipment_tag})
        CREATE (f:FailureEvent {id: $id, date: $date, description: $description, created_at: datetime()})
        CREATE (e)-[:HAS_FAILURE]->(f)
        RETURN f
        """
        return self.execute_query(query, {
            "id": event_id,
            "equipment_tag": equipment_tag,
            "date": date,
            "description": description
        })
    
    def link_document_to_equipment(self, doc_id: str, equipment_tag: str):
        """Link a document to equipment"""
        query = """
        MATCH (d:Document {id: $doc_id})
        MATCH (e:Equipment {tag: $equipment_tag})
        MERGE (d)-[:REFERENCES]->(e)
        RETURN d, e
        """
        return self.execute_query(query, {"doc_id": doc_id, "equipment_tag": equipment_tag})
    
    def link_document_to_person(self, doc_id: str, person_name: str):
        """Link a document to a person"""
        query = """
        MATCH (d:Document {id: $doc_id})
        MATCH (p:Person {name: $person_name})
        MERGE (d)-[:AUTHORED_BY]->(p)
        RETURN d, p
        """
        return self.execute_query(query, {"doc_id": doc_id, "person_name": person_name})
    
    def link_failure_to_root_cause(self, event_id: str, root_cause: str):
        """Link a failure event to its root cause"""
        query = """
        MATCH (f:FailureEvent {id: $event_id})
        SET f.root_cause = $root_cause
        RETURN f
        """
        return self.execute_query(query, {"event_id": event_id, "root_cause": root_cause})
    
    def add_interview_knowledge(self, interview_id: str, person_name: str, question: str, answer: str, confidence: str):
        """Add knowledge from an interview"""
        query = """
        MATCH (p:Person {name: $person_name})
        CREATE (i:Interview {id: $id, question: $question, answer: $answer, confidence: $confidence, created_at: datetime()})
        CREATE (p)-[:PROVIDED]->(i)
        RETURN i
        """
        return self.execute_query(query, {
            "id": interview_id,
            "person_name": person_name,
            "question": question,
            "answer": answer,
            "confidence": confidence
        })
    
    def get_all_nodes(self) -> List[Dict]:
        """Get all nodes in the graph"""
        query = """
        MATCH (n)
        RETURN labels(n) as labels, properties(n) as properties
        """
        return self.execute_query(query)
    
    def get_all_relationships(self) -> List[Dict]:
        """Get all relationships in the graph"""
        query = """
        MATCH (a)-[r]->(b)
        RETURN type(r) as type, properties(a) as from, properties(b) as to, properties(r) as rel_props
        """
        return self.execute_query(query)
    
    def find_equipment_without_root_cause(self) -> List[Dict]:
        """Find equipment with failures but no documented root cause"""
        query = """
        MATCH (e:Equipment)-[:HAS_FAILURE]->(f:FailureEvent)
        WHERE f.root_cause IS NULL OR f.root_cause = ""
        RETURN e.tag as equipment_tag, collect(f.id) as failure_ids
        """
        return self.execute_query(query)
    
    def find_missing_procedures(self) -> List[Dict]:
        """Find procedures referenced but not documented"""
        query = """
        MATCH (d:Document)
        WHERE d.type = 'work_order'
        MATCH (d)-[:REFERENCES]->(e:Equipment)
        WHERE NOT EXISTS {
            MATCH (p:Document)-[:REFERENCES]->(e)
            WHERE p.type = 'procedure'
        }
        RETURN e.tag as equipment_tag, collect(d.id) as work_order_ids
        """
        return self.execute_query(query)
    
    def find_retired_personnel(self) -> List[Dict]:
        """Find personnel who appeared in old records but not recent ones"""
        query = """
        MATCH (p:Person)-[:AUTHORED_BY]->(d:Document)
        WITH p, max(d.created_at) as last_seen
        WHERE last_seen < datetime() - duration('P1Y')
        RETURN p.name as name, p.role as role, toString(last_seen) as last_seen
        """
        return self.execute_query(query)
    
    def search_graph(self, search_term: str) -> List[Dict]:
        """Search the graph for matching nodes"""
        query = """
        MATCH (n)
        WHERE any(prop in keys(n) WHERE toString(n[prop]) CONTAINS $search_term)
        RETURN labels(n) as labels, properties(n) as properties
        """
        return self.execute_query(query, {"search_term": search_term})

"""
Demo setup script to load sample documents and populate the knowledge graph
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from document_ingestion.processor import DocumentProcessor
from document_ingestion.router import documents_store
from knowledge_graph.graph_manager import KnowledgeGraphManager

def load_sample_documents():
    """Load sample documents into the system"""
    processor = DocumentProcessor()
    sample_dir = "./data/sample_documents"
    
    if not os.path.exists(sample_dir):
        print(f"Sample directory {sample_dir} not found")
        return
    
    print("Loading sample documents...")
    
    for filename in os.listdir(sample_dir):
        if filename.endswith('.txt'):
            file_path = os.path.join(sample_dir, filename)
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Process document
            result = processor.process_document(file_path, filename)
            result["id"] = len(documents_store) + 1
            documents_store.append(result)
            
            print(f"✓ Loaded: {filename}")
    
    print(f"\nTotal documents loaded: {len(documents_store)}")

def populate_knowledge_graph():
    """Populate knowledge graph with sample data"""
    graph = KnowledgeGraphManager()
    
    if not graph.connect():
        print("Failed to connect to Neo4j. Skipping graph population.")
        return
    
    print("\nPopulating knowledge graph...")
    
    # Add equipment
    graph.add_equipment("P-104", "Centrifugal Pump", "Feed Pump Station A")
    graph.add_equipment("M-201", "Motor", "Main Compressor Station")
    graph.add_equipment("V-301", "Control Valve", "Process Line B")
    graph.add_equipment("P-205", "Transfer Pump", "Secondary Station")
    graph.add_equipment("V-402", "Relief Valve", "Pressure Relief System")
    print("✓ Added equipment nodes")
    
    # Add people
    graph.add_person("John Smith", "Senior Technician")
    graph.add_person("Jane Doe", "Technician")
    graph.add_person("Robert Johnson", "Maintenance Engineer")
    graph.add_person("Michael Brown", "Inspector")
    print("✓ Added person nodes")
    
    # Add failure events
    graph.add_failure_event("FE-001", "P-104", "2024-01-15", "Seal failure with vibration")
    graph.add_failure_event("FE-002", "P-104", "2024-03-20", "Recurring seal failure")
    graph.add_failure_event("FE-003", "P-104", "2024-06-10", "Third seal failure")
    print("✓ Added failure events")
    
    # Add documents
    for doc in documents_store:
        graph.add_document(str(doc["id"]), doc["filename"], doc["file_type"], doc["text"])
    print("✓ Added document nodes")
    
    # Link documents to equipment
    for doc in documents_store:
        for tag in doc["entities"]["equipment_tags"]:
            graph.link_document_to_equipment(str(doc["id"]), tag)
    print("✓ Linked documents to equipment")
    
    # Link documents to people
    for doc in documents_store:
        for person in doc["entities"]["personnel"]:
            graph.link_document_to_person(str(doc["id"]), person)
    print("✓ Linked documents to people")
    
    graph.close()
    print("\nKnowledge graph populated successfully!")

if __name__ == "__main__":
    load_sample_documents()
    populate_knowledge_graph()
    print("\n✓ Demo setup complete!")

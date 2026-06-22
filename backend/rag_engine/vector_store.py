import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class VectorStoreManager:
    def __init__(self):
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma")
        os.makedirs(self.persist_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = None
        
    def get_or_create_collection(self, name: str = "industrial_knowledge"):
        """Get or create a collection"""
        if self.collection is None:
            self.collection = self.client.get_or_create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"}
            )
        return self.collection
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to the vector store"""
        collection = self.get_or_create_collection()
        
        ids = []
        texts = []
        metadatas = []
        
        for doc in documents:
            ids.append(doc.get("id", str(hash(doc["text"]))))
            texts.append(doc["text"])
            metadatas.append({
                "filename": doc.get("filename", ""),
                "file_type": doc.get("file_type", ""),
                "entities": str(doc.get("entities", {})),
                "document_id": doc.get("id", "")
            })
        
        # Add in chunks to avoid size limits
        chunk_size = 100
        for i in range(0, len(ids), chunk_size):
            collection.add(
                ids=ids[i:i+chunk_size],
                documents=texts[i:i+chunk_size],
                metadatas=metadatas[i:i+chunk_size]
            )
        
        return {"status": "success", "added": len(ids)}
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        collection = self.get_or_create_collection()
        
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        formatted_results = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if results["distances"] else None
                })
        
        return formatted_results
    
    def delete_document(self, doc_id: str):
        """Delete a document from the vector store"""
        collection = self.get_or_create_collection()
        collection.delete(ids=[doc_id])
        return {"status": "success"}
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        collection = self.get_or_create_collection()
        count = collection.count()
        return {"document_count": count}

from typing import List, Dict, Any
import openai
import os
from dotenv import load_dotenv

load_dotenv()

class ConversationalCopilot:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
    
    def generate_answer(self, query: str, context_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate an answer with citations from context documents"""
        
        # Format context for the prompt
        context_text = ""
        citations = []
        
        for i, doc in enumerate(context_docs, 1):
            context_text += f"\n[Document {i}]\n"
            context_text += f"Source: {doc['metadata'].get('filename', 'Unknown')}\n"
            context_text += f"Content: {doc['text'][:500]}...\n"
            citations.append({
                "index": i,
                "filename": doc['metadata'].get('filename', 'Unknown'),
                "document_id": doc['metadata'].get('document_id', ''),
                "relevance": 1 - doc.get('distance', 0)
            })
        
        system_prompt = """You are an industrial knowledge assistant for a manufacturing plant. 
Your role is to answer questions about equipment, maintenance, safety procedures, and operational knowledge.
Always base your answers on the provided context documents.
Cite your sources using [Document X] notation.
If the information is not available in the context, clearly state that.
Be concise and practical in your responses."""
        
        user_prompt = f"""Context documents:
{context_text}

Question: {query}

Please provide a clear, well-structured answer with citations."""
        
        try:
            if self.api_key:
                response = openai.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    max_tokens=1000
                )
                
                answer = response.choices[0].message.content
            else:
                # Fallback without API key
                answer = self._generate_fallback_answer(query, context_docs)
            
            return {
                "answer": answer,
                "citations": citations,
                "source_count": len(context_docs),
                "has_context": len(context_docs) > 0
            }
            
        except Exception as e:
            return {
                "answer": f"Error generating answer: {str(e)}",
                "citations": [],
                "source_count": 0,
                "has_context": False
            }
    
    def _generate_fallback_answer(self, query: str, context_docs: List[Dict[str, Any]]) -> str:
        """Generate a simple answer without LLM API"""
        if not context_docs:
            return "I don't have enough information in the knowledge base to answer this question. Please upload relevant documents or check if this information exists in the system."
        
        # Simple keyword matching fallback
        query_lower = query.lower()
        relevant_snippets = []
        
        for doc in context_docs:
            text = doc['text'].lower()
            if any(word in text for word in query_lower.split()):
                relevant_snippets.append(doc['text'][:300])
        
        if relevant_snippets:
            return f"Based on the available documents, here's what I found:\n\n" + "\n\n".join(relevant_snippets[:3]) + "\n\n[Note: Full AI responses require OpenAI API key]"
        else:
            return "I found documents but couldn't locate specific information matching your query. Try rephrasing your question or upload more relevant documents."
    
    def extract_equipment_info(self, text: str) -> Dict[str, Any]:
        """Extract equipment-related information from text"""
        import re
        
        equipment_tags = re.findall(r'\b[A-Z]{1,2}-\d{3,4}\b', text)
        
        return {
            "equipment_tags": equipment_tags,
            "has_equipment_reference": len(equipment_tags) > 0
        }

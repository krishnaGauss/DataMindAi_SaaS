#plugin llm service
import os
import logging
from typing import List, Dict, Any, Optional
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import Document

from .vector_service import VectorService, PLUGIN_COLLECTION_NAME, chroma_client, embeddings
from utils.prompt_loader import load_prompt

logger = logging.getLogger(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            temperature=0.3,
            model_name="gpt-3.5-turbo",
            openai_api_key=OPENAI_API_KEY,
            max_tokens=2000
        )
        self.vector_service = VectorService()
        logger.info("LLMService initialized")
    
    def _load_chat_prompt(self) -> str:
        """Load the chat prompt template"""
        try:
            return load_prompt("plugin_chat_prompt")
        except FileNotFoundError:
            # fallback if prompt file not_found
            return """You are a helpful assistant for a knowledge base.

Use the following context to answer the user's question. If you cannot find the answer in the context, say so clearly.

Context:
{context}

User Question: {question}

Answer:"""
    
    def _query_vectors(self, project_id: str, query: str, k: int = 5) -> List[Document]:
       #queries mongodb for spefic project filter
        if not project_id:
            logger.error(" project_id is required for vector query")
            raise ValueError("project_id is required for vector query")
        
        try:
            # Use similarity search with mandatory project_id filter
            results = self.vector_service.vector_store.similarity_search(
                query=query,
                k=k,
                filter={"project_id": project_id}  
            )
            
            logger.info(f"Retrieved {len(results)} chunks for project {project_id[:8]}...")
            return results
            
        except Exception as e:
            logger.error(f"Vector query failed: {e}")
            return []
    
    def _format_sources(self, documents: List[Document]) -> List[Dict[str, str]]:
        sources = []
        seen = set()
        
        for doc in documents:
            filename = doc.metadata.get("filename", "Unknown")
            if filename not in seen:
                seen.add(filename)
                sources.append({
                    "filename": filename,
                    "preview": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                })
        
        return sources
    
    async def query_with_context(
        self, 
        project_id: str, 
        message: str,
        include_sources: bool = True
    ) -> Dict[str, Any]:
        
        logger.info(f"RAG query for project {project_id[:8]}...: {message[:50]}...")
        
        # Step 1: RETRIEVE - Get relevant chunks from ChromaDB
        relevant_docs = self._query_vectors(project_id, message)
        
        if not relevant_docs:
            logger.warning(f" No relevant documents found for project {project_id[:8]}...")
            return {
                "response": "I couldn't find any relevant information in the indexed documents to answer your question. Please make sure data has been ingested for this project.",
                "sources": []
            }
        
        # Step 2: AUGMENT - Build context from retrieved documents
        context = "\n\n---\n\n".join([doc.page_content for doc in relevant_docs])
        
        # Load and format prompt
        prompt_template = self._load_chat_prompt()
        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=prompt_template
        )
        
        formatted_prompt = prompt.format(context=context, question=message)
        
        # Step 3: GENERATE - Call LLM
        try:
            response = await self.llm.apredict(formatted_prompt)
            logger.info(f"LLM response generated for project {project_id[:8]}...")
            
            result = {
                "response": response.strip()
            }
            
            if include_sources:
                result["sources"] = self._format_sources(relevant_docs)
            
            return result
            
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            # Return generic error - do not expose internal details
            return {
                "response": "Unable to process your request at this time. Please try again later.",
                "sources": []
            }


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get or create the LLM service singleton"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

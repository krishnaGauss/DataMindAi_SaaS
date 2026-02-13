from utils.prompt_loader import load_prompt
from typing import Dict, Any
from langchain_openai import ChatOpenAI

import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

table_llm = ChatOpenAI(
    temperature=0.3,
    model_name="gpt-3.5-turbo",
    openai_api_key=OPENAI_API_KEY
)

def detect_table_request(message: str) -> bool:
    """Detect if the user is requesting a table or comparison"""
    table_keywords = [
        'table', 'comparison', 'compare', 'versus', 'vs', 
        'difference', 'similarities', 'contrast',
        'side by side', 'breakdown', 'overview',
        'list of', 'summary table', 'chart',
        'show me a table', 'create a table', 'make a table',
        'tabular', 'matrix', 'grid'
    ]
    
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in table_keywords)


def generate_table_prompt(question: str, context: str) -> str:
    #load and populate table prompt
    template = load_prompt("table_prompts")
    return template.format(question=question, context=context)


def extract_table_context(vector_store, question: str, k: int = 3) -> str:
    """Extract more context for table generation"""
    try:
        # Get more documents
        docs = vector_store.similarity_search(question, k=k)
        
        context_parts = []
        for i, doc in enumerate(docs):
            filename = doc.metadata.get("filename", "Unknown")
            page = doc.metadata.get("page", "")
            page_info = f" (page {page + 1})" if page != "" else ""
            
            context_parts.append(f"Source {i+1} [{filename}{page_info}]:\n{doc.page_content}")
        
        return "\n\n".join(context_parts)
    except Exception as e:
        print(f"Error extracting table context: {e}")
        return ""


async def generate_table_response(question: str, vector_store, session_id: str) -> Dict[str, Any]:
    """Generate a table-formatted response"""
    try:
        # Extract relevant context
        context = extract_table_context(vector_store, question, k=3)
        
        if not context.strip():
            return {
                "response": "I couldn't find sufficient information in the documents to create a table. Please ensure the documents contain relevant data for your comparison or table request.",
                "source_documents": [],
                "is_table": False
            }
        
        # Generate table using specialized prompt
        table_prompt = generate_table_prompt(question, context)
        
        # Get response from LLM
        response = table_llm.predict(table_prompt)
        
        # Extract source documents
        docs = vector_store.similarity_search(question, k=3)
        source_docs = []
        for doc in docs:
            filename = doc.metadata.get("filename", "Unknown")
            page = doc.metadata.get("page", "")
            page_info = f" (page {page + 1})" if page != "" else ""
            source_docs.append(f"{filename}{page_info}")
        
        return {
            "response": response,
            "source_documents": list(set(source_docs)),
            "is_table": True
        }
        
    except Exception as e:
        print(f"Error generating table: {e}")
        return {
            "response": f"I encountered an error while creating the table: {str(e)}",
            "source_documents": [],
            "is_table": False
        }


def parse_markdown_table(markdown: str) -> Dict[str, Any]:
    """Parse a markdown table into a structured dictionary."""
    lines = [line.strip() for line in markdown.strip().split('\n')]
    
    table_lines = [line for line in lines if line.startswith('|')]
    
    if not table_lines or len(table_lines) < 2:
        return {"headers": [], "rows": [], "explanation": markdown, "notes": ""}

    explanation_parts = []
    notes_parts = []
    table_started = False

    for line in lines:
        if line.startswith('|'):
            table_started = True
        elif not table_started:
            explanation_parts.append(line)
        else:
            notes_parts.append(line)

    explanation = "\n".join(explanation_parts).strip()
    notes = "\n".join(notes_parts).strip()

    header_line = table_lines[0]
    headers = [h.strip() for h in header_line.strip('|').split('|')]
    
    rows = []
    for row_line in table_lines[2:]:
        row_data = [r.strip() for r in row_line.strip('|').split('|')]
        if len(row_data) == len(headers):
            rows.append(row_data)
            
    return {"headers": headers, "rows": rows, "explanation": explanation, "notes": notes}


async def generate_table_response(question: str, vector_store, session_id: str) -> Dict[str, Any]:
    """Generate a table-formatted response"""
    try:
        context = extract_table_context(vector_store, question, k=3)
        
        if not context.strip():
            return {
                "response": "I couldn't find sufficient information to create a table.",
                "source_documents": [],
                "is_table": False
            }
        
        table_prompt = generate_table_prompt(question, context)
        response_text = await table_llm.apredict(table_prompt)
        
        table_data = parse_markdown_table(response_text)
        
        docs = vector_store.similarity_search(question, k=3)
        source_docs = []
        for doc in docs:
            filename = doc.metadata.get("filename", "Unknown")
            page = doc.metadata.get("page", "")
            page_info = f" (page {page + 1})" if page != "" else ""
            source_docs.append(f"{filename}{page_info}")
        
        return {
            "response": response_text,
            "source_documents": list(set(source_docs)),
            "is_table": True,
            "table_data": table_data
        }
        
    except Exception as e:
        print(f"Error generating table: {e}")
        return {
            "response": f"I encountered an error while creating the table: {str(e)}",
            "source_documents": [],
            "is_table": False
        }


#vector store and conversation chain service module.
#manages ChromaDB, embeddings, LLM, and conversation chains.

import os
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chat_models import ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
import chromadb
from chromadb.config import Settings

from utils.prompt_loader import load_prompt

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize embeddings and LLM
embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
llm = ChatOpenAI(
    temperature=0.3,
    model_name="gpt-3.5-turbo",
    openai_api_key=OPENAI_API_KEY,
    max_tokens=2000
)
 
# Specialized llm for table generation
table_llm = ChatOpenAI(
    temperature=0.3,
    model_name="gpt-3.5-turbo",
    openai_api_key=OPENAI_API_KEY
)

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path="./chroma_db",
    settings=Settings(
        anonymized_telemetry=False,
        allow_reset=True
    )
)

# Global variables to store vector store and conversation chains per session
vector_store = None
conversation_chains = {}  # session_id -> conversation_chain
session_chat_histories = {}  # session_id -> chat_history


def get_embeddings():
    """Get the embeddings instance"""
    return embeddings


def get_llm():
    """Get the LLM instance"""
    return llm


def get_table_llm():
    """Get the table LLM instance"""
    return table_llm


def get_vector_store():
    """Get the current vector store"""
    global vector_store
    return vector_store


def set_vector_store(vs):
    """Set the vector store"""
    global vector_store
    vector_store = vs


def create_vector_store(collection_name: str = "documents"):
    """Create or get existing vector store"""
    try:
        return Chroma(
            client=chroma_client,
            collection_name=collection_name,
            embedding_function=embeddings
        )
    except:
        return Chroma(
            client=chroma_client,
            collection_name=collection_name,
            embedding_function=embeddings
        )


def create_conversation_chain(session_id: str, collection_name: str = "documents"):
    """Create conversation chain for a specific session"""
    global conversation_chains, session_chat_histories
    
    vs = create_vector_store(collection_name)
    
    # Check if vector store has any documents
    try:
        test_results = vs.similarity_search("test", k=1)
        has_documents = len(test_results) > 0
    except:
        has_documents = False
    
    if not has_documents:
        return None
    
    # Initialize chat history for this session if it doesn't exist
    if session_id not in session_chat_histories:
        session_chat_histories[session_id] = []

    try:
        retrieval_prompt_template = load_prompt("retrieval_prompt")
    except FileNotFoundError:
        retrieval_prompt_template = """Given the following documents and chat history, answer the question comprehensively.
Chat History:
{chat_history}

Documents:
{context}

Question: {question}

Instructions:
1. Reference specific data from the documents
2. If the question requires calculations, show all steps
3. If data needs to be filtered (e.g., by warehouse), list which items/rows match the criteria
4. Provide complete, specific answers with numbers and details

Answer:"""

    # Prompt template
    enhanced_prompt = PromptTemplate(
        input_variables=["chat_history", "context", "question"],
        template=retrieval_prompt_template
    )
    
    
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
        output_key="answer", 
        human_prefix="User",
        ai_prefix="Assistant"
    )
    
    conversation_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vs.as_retriever(search_kwargs={"k": 3}),
        memory=memory,
        return_source_documents=True,
        verbose=True,
        chain_type="stuff",
        combine_docs_chain_kwargs={
            "prompt": enhanced_prompt,
            "document_variable_name": "context"
        },
        get_chat_history=lambda h: "\n".join([f"User: {x[0]}\nAssistant: {x[1]}" for x in h])
    )
    
    conversation_chains[session_id] = conversation_chain
    return conversation_chain


def get_conversation_chain(session_id: str, collection_name: str = "documents"):
    """Get or create conversation chain for session"""
    if session_id not in conversation_chains:
        return create_conversation_chain(session_id, collection_name)
    return conversation_chains[session_id]

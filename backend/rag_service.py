# backend/rag_service.py

import os
import time
from dotenv import load_dotenv
from pymongo import MongoClient

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_groq import ChatGroq

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough

# -----------------------------
# Load environment
# -----------------------------
load_dotenv()

# -----------------------------
# Initialize LLM (ONCE)
# -----------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("❌ GROQ_API_KEY is missing. Please set it in .env")

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.3
)

# -----------------------------
# Prompt Template
# -----------------------------
PROMPT_TEMPLATE = PromptTemplate(
    template="""
You are a helpful assistant for the AI Internship program.

Use ONLY the retrieved context below to answer the question.
If the answer is not explicitly found in the context, respond with:
"I don't know."

Keep your answer concise and clear.

Context:
{context}

Question:
{question}

Answer:
""",
    input_variables=["context", "question"]
)

# -----------------------------
# MongoDB Config
# -----------------------------
MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("MONGODB_DB_NAME")
COLLECTION_NAME = os.getenv("MONGODB_COLLECTION_NAME")
INDEX_NAME = os.getenv("MONGODB_VECTOR_INDEX_NAME", "vector_index")

# Optional safety check — prevents runtime errors if env vars missing
if not all([MONGODB_URI, DB_NAME, COLLECTION_NAME]):
    raise RuntimeError("❌ MongoDB environment variables missing. Please set MONGODB_URI, DB_NAME, and COLLECTION_NAME in .env")

# -----------------------------
# Initialize Vector Store (ONCE)
# -----------------------------
def load_vector_store():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    client = MongoClient(MONGODB_URI)
    collection = client[DB_NAME][COLLECTION_NAME]

    return MongoDBAtlasVectorSearch(
        collection=collection,
        embedding=embeddings,
        index_name=INDEX_NAME
    )


# Load once at import time (important for performance)
vector_store = load_vector_store()


# -----------------------------
# Query Function (Simplified)
# -----------------------------
def query_vector_store(query: str):
    start_time = time.time()   # ⬅️ ADD THIS
    
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    try:
        docs = retriever.invoke(query)

        if not docs:
            return {"answer": "I don't know.", "sources": []}

        context_text = "\n\n".join(
            [f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(docs)]
        )

        # Format prompt properly using keywords
        prompt_str = PROMPT_TEMPLATE.format(
            context=context_text,
            question=query
        )

        # Call LLM directly
        response = llm.invoke(prompt_str)

        answer_text = response.content.strip()
        
        
        elapsed = time.time() - start_time   # ⬅️ ADD THIS
        print(f"[RAG] Query processed in {elapsed:.2f}s")  # or logger if you want
        
        return {
            "answer": answer_text,
            "sources": [doc.page_content[:500] for doc in docs]
        }

    except Exception as e:
        return {"answer": f"Error generating answer: {str(e)}", "sources": []}

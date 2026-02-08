# backend/ingest.py

import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# -----------------------------
# Path to Markdown Dataset
# -----------------------------
DATA_PATH = Path(__file__).parent.parent / "data" / "documents" / "rag_faq.md"

# -----------------------------
# MongoDB Config (from .env)
# -----------------------------
MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("MONGODB_DB_NAME")
COLLECTION_NAME = os.getenv("MONGODB_COLLECTION_NAME")
INDEX_NAME = os.getenv("MONGODB_VECTOR_INDEX_NAME", "vector_index")

# ✅ Validate environment variables
if not all([MONGODB_URI, DB_NAME, COLLECTION_NAME]):
    raise RuntimeError(
        "❌ MongoDB environment variables missing. "
        "Please set MONGODB_URI, DB_NAME, and COLLECTION_NAME in .env"
    )

# -----------------------------
# Load Markdown File
# -----------------------------
def load_markdown_text(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Markdown file not found at {path}")

    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# -----------------------------
# Main Ingestion Logic
# -----------------------------
def main():
    print("📄 Loading Markdown dataset...")
    raw_text = load_markdown_text(DATA_PATH)

    print("✂️ Splitting text into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,  # smaller chunks for better retrieval
        chunk_overlap=50,
        separators=[
            "\n## ",
            "\n**Q:",
            "\n\n",
            "\n",
            " ",
            ""
        ]
    )

    chunks = text_splitter.split_text(raw_text)
    print(f"✅ Created {len(chunks)} chunks")

    print("🧠 Loading embeddings model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("📦 Connecting to MongoDB Atlas...")
    client = MongoClient(MONGODB_URI)
    collection = client[DB_NAME][COLLECTION_NAME]

    # Optional: clear old embeddings before re-ingestion
    print("🧹 Clearing old embeddings from collection...")
    collection.delete_many({})

    print("🚀 Ingesting embeddings into MongoDB Atlas...")
    MongoDBAtlasVectorSearch.from_texts(
        texts=chunks,
        embedding=embeddings,
        collection=collection,
        index_name=INDEX_NAME
    )

    print("🎉 Markdown ingestion complete!")

if __name__ == "__main__":
    main()

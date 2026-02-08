from backend.rag_service import load_vector_store

# Load MongoDB Vector Store
vector_store = load_vector_store()

# Test similarity search
docs = vector_store.similarity_search(
    "What is this bot about?",
    k=3
)

print(f"Documents found: {len(docs)}")

for i, doc in enumerate(docs, 1):
    print(f"\n--- Document {i} ---")
    print(doc.page_content[:300])

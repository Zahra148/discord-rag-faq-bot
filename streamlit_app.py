import streamlit as st
import requests

# -----------------------------
# Backend API Config
# -----------------------------
API_URL = "http://localhost:8000/api/rag-query"

st.set_page_config(
    page_title="AI Internship RAG Assistant",
    page_icon="🤖",
    layout="wide"
)

# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.title("🤖 RAG System")

    st.markdown("### ⚙️ System Info")
    st.markdown("""
    **LLM:** LLaMA 3.1 (Groq)  
    **Embeddings:** MiniLM  
    **Vector DB:** MongoDB Atlas  
    **Top K Retrieval:** 3  
    """)

    st.divider()

    st.markdown("💡 Answers are generated ONLY from internal documents.")

# -----------------------------
# Header
# -----------------------------
st.title("🤖 AI Internship RAG Assistant")
st.caption("Groq + LangChain + MongoDB Atlas")

# Optional starter questions
st.markdown("### 💬 Try asking:")
st.markdown("""
- What is the AI Bootcamp?
- Can interns start work early?
- How does RAG work?
""")

st.markdown("---")

# -----------------------------
# Session State (Chat History)
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Render Messages
# -----------------------------
for msg in st.session_state.messages:
    avatar = "🤖" if msg["role"] == "assistant" else "🧑"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# -----------------------------
# User Input
# -----------------------------
query = st.chat_input("Ask a question from internal documents...")

if query:
    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    with st.chat_message("user", avatar="🧑"):
        st.markdown(query)

    # Assistant response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Retrieving relevant context..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"query": query},
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No answer returned.")
                    sources = data.get("sources", [])

                else:
                    answer = f"❌ API Error ({response.status_code})"
                    sources = []

            except Exception as e:
                answer = f"❌ Backend not reachable: {e}"
                sources = []

        st.markdown(answer)

        # Optional: Show retrieved chunks (first 300-500 chars)
        #if sources and answer.strip() != "I don't know.":
        #    with st.expander("📄 Retrieved Context"):
        #        for i, chunk in enumerate(sources):
        #           st.markdown(f"**Chunk {i+1}:**")
        #            st.write(chunk[:500])
        #           st.markdown("---")

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

# run.py
import threading
import uvicorn
from backend.rag_service import build_vector_store  # backend initialization
from bot.discord_bot import run_bot

print("Starting API and Discord bot...")

# Initialize backend (vector store, etc.)
vector_store = build_vector_store()  # <-- call it here

# Run FastAPI in a thread
def start_api():
    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=False)

api_thread = threading.Thread(target=start_api)
api_thread.start()

# Run Discord bot
run_bot()

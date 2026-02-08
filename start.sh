#!/bin/bash
# start.sh - Run FastAPI backend and Discord bot

# Run FastAPI backend in the background
uvicorn backend.main:app --host 0.0.0.0 --port 8000 &

# Run Discord bot
python bot/discord_bot.py

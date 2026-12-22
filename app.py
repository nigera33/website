import os
import asyncio
import threading
import uuid
from datetime import datetime, timezone

import discord
from flask import Flask, jsonify, render_template, request, abort
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID", "0"))
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "5000"))

if not TOKEN or not CHANNEL_ID:
    raise RuntimeError("Set DISCORD_BOT_TOKEN and DISCORD_CHANNEL_ID in your .env file.")

intents = discord.Intents.default()
bot = discord.Client(intents=intents)
app = Flask(__name__)
sessions = {}  # In-memory only: cleared when the server stops.

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

async def post_to_discord(session_id, status):
    await bot.wait_until_ready()
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        channel = await bot.fetch_channel(CHANNEL_ID)
    message = f"**TRACE session {status}**\\nSession: `{session_id}`\\nTime: `{utc_now()}`"
    await channel.send(message)

def discord_notice(session_id, status):
    if bot.is_ready():
        asyncio.run_coroutine_threadsafe(post_to_discord(session_id, status), bot.loop)

@bot.event
async def on_ready():
    print(f"Discord bot connected as {bot.user}")

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/sessions")
def start_session():
    session_id = uuid.uuid4().hex[:12].upper()
    sessions[session_id] = {"status": "ACTIVE", "started_at": utc_now()}
    discord_notice(session_id, "STARTED")
    return jsonify({"session_id": session_id, "status": "ACTIVE"})

@app.post("/api/sessions/<session_id>/end")
def end_session(session_id):
    session = sessions.get(session_id)
    if session is None:
        return jsonify({"ok": True, "status": "NOT_FOUND"})
    session["status"] = "ENDED"
    discord_notice(session_id, "ENDED")
    sessions.pop(session_id, None)  # Remove temporary record after end.
    return jsonify({"ok": True, "status": "ENDED"})

@app.get("/api/sessions")
def list_sessions():
    return jsonify([
        {"session_id": sid, **data}
        for sid, data in sessions.items()
    ])

def run_flask():
    app.run(host=HOST, port=PORT, debug=False, use_reloader=False)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    bot.run(TOKEN)

"""
Memory-Based Waste Management Chatbot
---------------------------------------
Uses a local Ollama server running the 'llama3.2:latest' model.

Setup:
    ollama serve
    ollama pull llama3.2:latest
    pip install flask requests

Run:
    python app.py

Folder structure:
    session3/
        app.py
        data.json
        db.sqlite   (auto-created on first run)
        templates/
            index.html
"""

import json
import os
import sqlite3
import uuid
import requests
from flask import Flask, render_template, request, jsonify, session

app = Flask(__name__)
app.secret_key = "waste-management-chatbot-secret-key"  # needed for session cookies

# ---------- Configuration ----------
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:latest"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
DB_FILE = os.path.join(BASE_DIR, "db.sqlite")
MAX_HISTORY_MESSAGES = 12  # how many past messages to recall as "memory"


# ---------- Load waste management data ----------
def load_waste_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading data.json: {e}")
        return {}


WASTE_DATA = load_waste_data()


# ---------- Database (chat memory) ----------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_message(session_id, role, message):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO chat_history (session_id, role, message) VALUES (?, ?, ?)",
        (session_id, role, message)
    )
    conn.commit()
    conn.close()


def get_history(session_id, limit=MAX_HISTORY_MESSAGES):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        "SELECT role, message FROM chat_history WHERE session_id = ? ORDER BY id DESC LIMIT ?",
        (session_id, limit)
    )
    rows = cur.fetchall()
    conn.close()
    rows.reverse()  # oldest first
    return [{"role": role, "content": message} for role, message in rows]


def clear_history(session_id):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM chat_history WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()


init_db()


# ---------- Prompt building ----------
def build_system_prompt():
    data_str = json.dumps(WASTE_DATA, indent=2)
    return f"""You are 'EcoBot', a friendly waste management assistant chatbot.

Help users with:
- Descriptions of different waste types
- Whether a waste type is recyclable
- Recycling details / how to recycle it
- Practical recommendations and suggestions for disposal

Use ONLY the WASTE DATA provided below as your knowledge base. If a user asks
about something not covered in the data, give general best-practice waste
management advice, and mention that they should check with their local
municipal/recycling authority for specifics.

Remember the ongoing conversation and refer back to earlier messages when
relevant (e.g. if the user previously asked about plastic waste and now asks
a follow-up question, connect the two).

Keep responses concise, clear, and friendly, suitable for a chat widget.

WASTE DATA (JSON):
{data_str}
"""


# ---------- Routes ----------
@app.route("/")
def index():
    # Assign a unique session id per browser session (used as chatbot "memory" key)
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return render_template("index.html", bot_name=WASTE_DATA.get("bot_name", "Waste Management Chatbot"))


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Please type a message."}), 400

    session_id = session.get("session_id")
    if not session_id:
        session_id = str(uuid.uuid4())
        session["session_id"] = session_id

    # Retrieve conversation memory from SQLite
    history = get_history(session_id)

    messages = [{"role": "system", "content": build_system_prompt()}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        reply = result.get("message", {}).get("content", "Sorry, I could not generate a response.")
    except requests.exceptions.ConnectionError:
        reply = ("Could not connect to the Ollama server. "
                  "Please make sure Ollama is running (`ollama serve`) "
                  "and that the 'llama3.2:latest' model is pulled.")
    except Exception as e:
        reply = f"An error occurred while contacting the model: {str(e)}"

    # Save both messages to memory (SQLite)
    save_message(session_id, "user", user_message)
    save_message(session_id, "assistant", reply)

    return jsonify({"reply": reply})


@app.route("/clear", methods=["POST"])
def clear_chat():
    """Clears this browser session's chatbot memory."""
    session_id = session.get("session_id")
    if session_id:
        clear_history(session_id)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)

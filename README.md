==========================================================
PyBuddy - Python for Beginners Chatbot
==========================================================

A memory-based chatbot that helps beginners learn Python
programming concepts, their type/category, detailed
explanations with examples, and best-practice recommendations
and suggestions. Built with Flask, SQLite (for conversation
memory), and Ollama (llama3.2:latest) as the local LLM backend.
The UI uses Bootstrap only - a floating chat icon in the
bottom-right corner opens a slide-in chat window.

----------------------------------------------------------
PROJECT STRUCTURE
----------------------------------------------------------

session3/
    app.py              - Flask backend (routes, Ollama integration, SQLite memory)
    data.json           - Python topics knowledge base (type, description, details, recommendations)
    db.sqlite           - Auto-created SQLite database storing chat history/memory
    db_schema.txt        - Readable text version of the db.sqlite schema
    requirements.txt    - Python dependencies
    templates/
        index.html      - Bootstrap-only frontend with floating chatbot widget
    README.txt

----------------------------------------------------------
FEATURES
----------------------------------------------------------

- Floating chatbot icon (bottom-right) that opens a Bootstrap
  Offcanvas chat window - no custom JS needed for the open/close
  animation.

- Memory-based conversations - each browser session gets a
  unique ID; past messages are stored in db.sqlite and replayed
  to the model so it remembers earlier turns in the same chat.

- Python programming knowledge base (data.json) covering:
  Variables & Data Types, Operators, Conditional Statements,
  Loops, Functions, Lists & Tuples, Dictionaries, Exception
  Handling, Modules & Libraries, and Object-Oriented Programming.
  Each topic includes a description, type, detailed explanation
  with code examples, and recommendations/best practices.

- Bootstrap-only styling - no external CSS/JS files, just the
  Bootstrap CDN plus minimal inline styles/scripts for
  functionality.

- Clear memory button to reset the current conversation.

----------------------------------------------------------
REQUIREMENTS
----------------------------------------------------------

- Python 3.9+
- Ollama installed and running locally (https://ollama.com)
- llama3.2:latest model pulled in Ollama

----------------------------------------------------------
LOCAL SETUP
----------------------------------------------------------

1. Install and start Ollama:
   ollama serve
   ollama pull llama3.2:latest

2. Download this project and install dependencies:
   cd session3
   pip install -r requirements.txt

3. Run the Flask app:
   python app.py

4. Open in browser:
   http://localhost:5000

NOTE: The "templates" folder must sit directly next to app.py
(spelled exactly "templates", lowercase) - Flask looks for this
exact folder name by default, or index.html won't be found.

----------------------------------------------------------
API ENDPOINTS
----------------------------------------------------------

GET  /        - Renders the main webpage with the chat widget
POST /chat    - Accepts { "message": "..." }, returns bot reply
POST /clear   - Clears the current session's chat memory

----------------------------------------------------------
DEPLOYING ON RENDER
----------------------------------------------------------

1. Push this project to a GitHub repository.
2. Create a new Web Service on Render (https://render.com) and
   connect the repo.
3. Build Command:
   pip install -r requirements.txt
4. Start Command:
   gunicorn app:app

IMPORTANT: Render's servers cannot run Ollama themselves. The
app's /chat route calls http://localhost:11434, which only
works if Ollama is running on the same machine as the app. To
deploy successfully, either:
  - Host Ollama on a separate always-on server/VM and point the
    app at its public URL (e.g. via an OLLAMA_URL environment
    variable), OR
  - Swap the /chat logic to call a hosted LLM API instead of
    local Ollama.

----------------------------------------------------------
NOTES
----------------------------------------------------------

- db.sqlite is created automatically on first run if it doesn't
  exist (see db_schema.txt for its structure).
- Edit data.json to add more Python topics or update content -
  no code changes needed, it's loaded dynamically at startup.
- To reset all stored conversations, simply delete db.sqlite and
  restart the app (it will be recreated empty).

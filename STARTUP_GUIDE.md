# SAFARI AI - Complete Startup Guide

## Current Status ✅

- **Backend:** Running on port 8000
- **Frontend:** Running on port 8501
- **Ollama:** Ready (awaiting setup)

---

## Quick Start (All 3 Services)

Open **3 separate terminals** and run these commands:

### Terminal 1: Start Ollama (LLM Engine)
```bash
ollama serve
```
Expected output:
```
Listening on 127.0.0.1:11434
```

### Terminal 2: Start Backend (API Server)
```bash
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Expected output:
```
Uvicorn running on http://127.0.0.1:8000
```

### Terminal 3: Start Frontend (Web UI)
```bash
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
streamlit run frontend/app.py
```
Expected output:
```
Local URL: http://localhost:8501
```

---

## Access Your Application

Once all 3 terminals show success messages:

### 🏠 Home Page (Main Menu)
```
http://localhost:8501
```
Shows SAFARI AI welcome screen with navigation

### 💬 Chat with AI
```
http://localhost:8501/Ask_SAFARI_AI
```
Main chatbot interface - ask any question

### 📊 Other Pages
- Budget Analyzer: `http://localhost:8501/Budget_Analyzer`
- Procurement Hub: `http://localhost:8501/Procurement_Hub`
- Expense Guardian: `http://localhost:8501/Expense_Guardian`
- Cross-Channel: `http://localhost:8501/Cross_Channel`

### ⚙️ API Documentation
```
http://localhost:8000/docs
```
Interactive API docs (Swagger UI)

---

## Configuration

### Port Settings
**File:** `.streamlit/config.toml`
```toml
[server]
port = 8501
headless = true
runOnSave = false
```

To change port, edit this file and update `port = 8501` to your desired port.

### Environment Variables
**File:** `.env`
```properties
# LLM Provider
LLM_PROVIDER=ollama
OLLAMA_API_URL=http://localhost:11434

# Or for OpenAI (requires API key)
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-...
```

---

## Troubleshooting

### ❌ "Cannot connect to backend"
**Problem:** Frontend can't reach API on port 8000

**Solution:**
```bash
# Check if backend is running
lsof -i :8000

# If not, start it:
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### ❌ "Port 8501 already in use"
**Problem:** Another app is using port 8501

**Solution:**
```bash
# Kill existing Streamlit process
pkill -f streamlit

# Then start fresh
streamlit run frontend/app.py
```

### ❌ "LLM not responding"
**Problem:** No response from Ollama

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# In another terminal, check connection
curl http://localhost:11434/api/tags

# If Ollama is not installed, download from https://ollama.ai
```

### ❌ "Opening wrong page (Ask_SAFARI_AI instead of home)"
**Problem:** Streamlit configuration not set correctly

**Solution:**
```bash
# Kill Streamlit
pkill -f streamlit

# Start with main app
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
streamlit run frontend/app.py

# Browser should open http://localhost:8501 (home page)
```

---

## What Each Service Does

### 🤖 Ollama (Port 11434)
- Free local LLM (language model)
- Powers natural language responses
- Keeps your data private (runs locally)
- Models: mistral, llama2, neural-chat, etc.

### 🔧 Backend API (Port 8000)
- FastAPI server
- Entry point: `/ai/chat` endpoint
- Routes queries to domain models
- Handles budget, procurement, expense, cross-channel analysis

### 🌐 Frontend (Port 8501)
- Streamlit web interface
- User-friendly chat interface
- File upload for CSV data
- Pages for different analysis types

---

## Typical Workflow

1. **Start Ollama** (Terminal 1)
   ```bash
   ollama serve
   ```

2. **Start Backend** (Terminal 2)
   ```bash
   cd /home/anyoshe/Desktop/safari_ai
   source venv/bin/activate
   uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

3. **Start Frontend** (Terminal 3)
   ```bash
   cd /home/anyoshe/Desktop/safari_ai
   source venv/bin/activate
   streamlit run frontend/app.py
   ```

4. **Open Browser**
   ```
   http://localhost:8501
   ```

5. **Test the System**
   - Ask a question: "What is budgeting?"
   - Upload a CSV file
   - Run analysis

---

## File Locations

| Service | File | Start Command |
|---------|------|---|
| Backend | `backend/main.py` | `uvicorn backend.main:app --port 8000` |
| Frontend (Home) | `frontend/app.py` | `streamlit run frontend/app.py` |
| Frontend (Chatbot) | `frontend/pages/0_Ask_SAFARI_AI.py` | Auto-loaded as page |
| Config | `.streamlit/config.toml` | Auto-read by Streamlit |
| Env vars | `.env` | Auto-read by Python |

---

## Test the Connection

### Backend Running?
```bash
curl http://127.0.0.1:8000/docs
# Should return API docs HTML
```

### Frontend Running?
```bash
curl http://localhost:8501
# Should return Streamlit HTML
```

### Ollama Running?
```bash
curl http://localhost:11434/api/tags
# Should return list of models
```

---

## Auto-Startup Script (Optional)

Create `start_safari_ai.sh`:
```bash
#!/bin/bash

echo "Starting SAFARI AI..."

# Terminal 1: Ollama
gnome-terminal -- bash -c "ollama serve; exec bash" &

# Terminal 2: Backend
gnome-terminal -- bash -c "cd /home/anyoshe/Desktop/safari_ai && source venv/bin/activate && uvicorn backend.main:app --host 127.0.0.1 --port 8000; exec bash" &

# Terminal 3: Frontend
gnome-terminal -- bash -c "cd /home/anyoshe/Desktop/safari_ai && source venv/bin/activate && streamlit run frontend/app.py; exec bash" &

echo "SAFARI AI started! Opening browser..."
sleep 5
open http://localhost:8501
```

Make executable:
```bash
chmod +x start_safari_ai.sh
./start_safari_ai.sh
```

---

## Summary

✅ **Backend:** `http://localhost:8000`
✅ **Frontend Home:** `http://localhost:8501`
✅ **Chatbot:** `http://localhost:8501/Ask_SAFARI_AI`
✅ **Ollama:** `http://localhost:11434`

All systems are now configured and ready to use!


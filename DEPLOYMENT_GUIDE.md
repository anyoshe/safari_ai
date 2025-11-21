# SAFARI AI Deployment Guide

## Pre-requisites

- Python 3.8+
- pip / conda
- 2GB disk space
- (Optional) PostgreSQL for persistent storage

## Installation

### 1. Clone/Setup Repository
```bash
cd /home/anyoshe/Desktop/safari_ai
```

### 2. Create Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Verify installation:
```bash
python -c "import fastapi, streamlit, pandas; print('✓ All packages installed')"
```

---

## Deployment Options

## Option 1: Local Development

### Run Streamlit Chatbot (Recommended for UI)
```bash
streamlit run frontend/5_AI_Chatbot.py
```
- Open: `http://localhost:8501`
- Interactive chat interface
- File upload support
- No terminal needed

### Run FastAPI Backend (For API Integration)
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Run Both Simultaneously
```bash
# Terminal 1
streamlit run frontend/5_AI_Chatbot.py

# Terminal 2
uvicorn backend.main:app --reload
```

---

## Option 2: Docker Containerization

### Create Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy code
COPY . .

# Expose ports
EXPOSE 8000 8501

# Run both services
CMD sh -c "uvicorn backend.main:app --host 0.0.0.0 --port 8000 & streamlit run frontend/5_AI_Chatbot.py --server.port 8501 --server.address 0.0.0.0"
```

### Build and Run
```bash
docker build -t safari-ai:latest .
docker run -p 8000:8000 -p 8501:8501 -v $(pwd)/data:/app/data safari-ai:latest
```

---

## Option 3: Production Server (nginx + Gunicorn)

### 1. Install Gunicorn
```bash
pip install gunicorn
```

### 2. Create FastAPI Service
```bash
gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 3. Configure nginx
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # API proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Streamlit proxy
    location / {
        proxy_pass http://127.0.0.1:8501/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 4. Systemd Service (Optional)
Create `/etc/systemd/system/safari-ai.service`:
```ini
[Unit]
Description=SAFARI AI Backend
After=network.target

[Service]
Type=notify
User=safariuser
WorkingDirectory=/opt/safari_ai
ExecStart=/opt/safari_ai/.venv/bin/gunicorn backend.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable safari-ai
sudo systemctl start safari-ai
sudo systemctl status safari-ai
```

---

## Option 4: Cloud Deployment

### Heroku
```bash
# Create Procfile
echo "web: streamlit run frontend/5_AI_Chatbot.py --server.port $PORT" > Procfile
echo "api: gunicorn backend.main:app --bind 0.0.0.0:$PORT" >> Procfile

# Deploy
heroku create safari-ai
git push heroku main
```

### AWS EC2
```bash
# Launch Ubuntu instance
# Connect via SSH

# Install Python
sudo apt update
sudo apt install python3 python3-venv python3-pip

# Clone repo
git clone <your-repo>
cd safari_ai

# Setup and run
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start with systemd (see above)
```

### Google Cloud Run
```bash
# Create .gcloudignore
echo ".venv
__pycache__
.git" > .gcloudignore

# Deploy
gcloud run deploy safari-ai \
    --source . \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars PORT=8080
```

---

## Configuration & Environment

### Environment Variables
```bash
export SAFARI_AI_ENV=production
export SAFARI_AI_LOG_LEVEL=info
export SAFARI_AI_MAX_SESSIONS=1000
export SAFARI_AI_SESSION_TTL=3600  # 1 hour
```

### Settings in Code
Edit `backend/brain/agent.py`:
```python
MAX_CONVERSATION_HISTORY = 100  # Limit history per session
MAX_SESSIONS = 1000  # Max concurrent sessions
SESSION_TTL = 3600  # Session timeout (seconds)
```

---

## Monitoring & Logging

### Check Logs

**Streamlit**:
```bash
# Logs in ~/.streamlit/logs/
tail -f ~/.streamlit/logs/*.log
```

**FastAPI**:
```bash
# STDOUT logs from gunicorn
journalctl -u safari-ai -f
```

### Health Check Endpoint
```bash
curl http://localhost:8000/
# Expected: {"status": "SAFARI AI backend running"}
```

---

## Data Management

### Backup Conversations
```python
import json
from backend.brain.agent import brain

# Export all sessions
for session_id, context in brain.conversations.items():
    with open(f"backup_{session_id}.json", "w") as f:
        json.dump(context.history, f, indent=2)
```

### Load Sample Data
```bash
# Place CSV files in data/
# - data/sample_budget.csv
# - data/sample_tenders.csv
# - data/sample_expenses.csv

# Automatically loaded by:
# GET /ai/sample-data
```

### Database Persistence (Optional)
```python
# Add to backend/brain/agent.py
from sqlalchemy import create_engine

engine = create_engine('postgresql://user:password@localhost/safari_ai')

# Save context to DB
def save_conversation(session_id, context):
    # INSERT INTO conversations VALUES (...)
    pass
```

---

## Performance Tuning

### 1. Caching
```python
# In agent.py
from functools import lru_cache

@lru_cache(maxsize=128)
def get_ppra_rates():
    return pd.read_csv('data/ppra_rates.csv')
```

### 2. Session Cleanup
```python
# Periodic cleanup of old sessions
import time

def cleanup_old_sessions(ttl=3600):
    for session_id, context in list(brain.conversations.items()):
        age = time.time() - context.created_at
        if age > ttl:
            del brain.conversations[session_id]

# Run in background scheduler
from apscheduler.schedulers.background import BackgroundScheduler
scheduler = BackgroundScheduler()
scheduler.add_job(cleanup_old_sessions, 'interval', minutes=10)
scheduler.start()
```

### 3. Async Processing
```python
# In ai_router.py
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=4)

@router.post("/ai/chat-async")
async def chat_async(req: ChatRequest):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(executor, brain.chat, ...)
    return result
```

---

## Security

### 1. API Authentication
```python
from fastapi.security import HTTPBearer, HTTPAuthCredential
from fastapi import Depends

security = HTTPBearer()

@router.post("/ai/chat")
async def chat_with_auth(req: ChatRequest, credentials: HTTPAuthCredential = Depends(security)):
    # Verify JWT token
    if not verify_token(credentials.credentials):
        raise HTTPException(status_code=401)
    # ... proceed
```

### 2. Rate Limiting
```bash
pip install slowapi
```

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/ai/chat")
@limiter.limit("10/minute")  # 10 requests per minute
async def chat_with_limit(req: ChatRequest):
    # ...
```

### 3. CORS Configuration
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Troubleshooting

### Issue: "Port already in use"
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>

# Or use different port
streamlit run frontend/5_AI_Chatbot.py --server.port 8502
```

### Issue: "Module not found"
```bash
# Ensure venv is activated
source .venv/bin/activate

# Reinstall packages
pip install --upgrade -r requirements.txt
```

### Issue: "Slow response"
```python
# Add profiling
import cProfile
cProfile.run('brain.chat(...)')

# Check memory usage
import psutil
psutil.Process().memory_info()
```

### Issue: "Out of memory"
```python
# Reduce session history
MAX_CONVERSATION_HISTORY = 20  # Was 100

# Implement session cleanup
cleanup_old_sessions(ttl=1800)  # 30 min timeout
```

---

## Testing in Production

### 1. Load Testing
```bash
pip install locust

# Create locustfile.py
# Run: locust -f locustfile.py --host http://localhost:8000
```

### 2. Health Checks
```bash
# Simple uptime check
watch -n 5 'curl -s http://localhost:8000/ | jq .'
```

### 3. Integration Tests
```bash
python test_api_integration.py
```

---

## Rollback Plan

### Version Control
```bash
# Tag releases
git tag v1.0.0
git push origin v1.0.0

# Rollback
git checkout v0.9.9
source .venv/bin/activate
pip install -r requirements.txt
systemctl restart safari-ai
```

---

## Support & Maintenance

- **Documentation**: `CHATBOT_README.md`, `IMPLEMENTATION_SUMMARY.md`
- **Tests**: `test_chatbot.py`, `test_api_integration.py`, `test_brain_ai.py`
- **Logs**: Check application logs for errors
- **Updates**: Keep dependencies updated with `pip install --upgrade -r requirements.txt`

---

## Quick Reference

| Task | Command |
|------|---------|
| Install | `pip install -r requirements.txt` |
| Dev (UI) | `streamlit run frontend/5_AI_Chatbot.py` |
| Dev (API) | `uvicorn backend.main:app --reload` |
| Test | `python test_chatbot.py` |
| Docker | `docker build -t safari-ai . && docker run -p 8000:8000 -p 8501:8501 safari-ai` |
| Production | `gunicorn backend.main:app --workers 4` |
| Check Health | `curl http://localhost:8000/` |

---

**Ready to deploy SAFARI AI!** 🚀

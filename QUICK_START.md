# 🦁 SAFARI AI - Quick Start Guide

**Your production-ready conversational AI system is ready to use!**

---

## 🚀 Start the System

### Method 1: Development Mode (Easy)

```bash
# Terminal 1: Start Backend API
cd ~/Desktop/safari_ai
source .venv/bin/activate
cd backend
python main.py
# Backend running on http://localhost:8000
```

```bash
# Terminal 2: Start Frontend UI
cd ~/Desktop/safari_ai
source .venv/bin/activate
streamlit run frontend/5_AI_Chatbot.py
# Frontend running on http://localhost:8501
```

### Method 2: Production Mode (Advanced)

```bash
# See DEPLOYMENT_GUIDE.md for:
# - Docker deployment
# - Kubernetes orchestration
# - AWS/GCP/Azure cloud deployment
# - Production configuration
```

---

## 💬 How to Use

### Via Streamlit UI (Recommended)
1. Open http://localhost:8501
2. Upload CSV files (budget, procurement, expenses)
3. Type your question in the chat
4. System intelligently routes to appropriate analyzer
5. View results with analysis details

### Via API (Developers)
```bash
curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user_123",
    "message": "Analyze my budget data"
  }'
```

---

## 🧪 Run Tests

```bash
# Test multi-turn conversation
python test_chatbot.py

# Test domain models
python test_brain_ai.py

# Test LLM integration
python test_llm_integration.py

# Full system verification
python verify_system.py
```

**Expected Result**: All tests passing ✅

---

## 🤖 Enable OpenAI (Optional)

### Step 1: Get API Key
1. Go to https://platform.openai.com/api/keys
2. Create new secret key
3. Copy the key (looks like: sk-...)

### Step 2: Configure
```bash
cp .env.example .env
# Edit .env and add your key:
# OPENAI_API_KEY=sk-your-key-here
```

### Step 3: Verify
```bash
python verify_system.py
# Should show: Fallback mode: Disabled (API key present)
```

**System now uses real GPT-3.5-turbo responses!** 🎉

---

## �� What Can It Analyze?

### Budget Analysis
✅ Find inflated costs  
✅ Detect duplicate entries  
✅ Validate geolocation  

### Procurement Review
✅ Identify overpriced bids  
✅ Check vendor compliance  
✅ Verify documentation  

### Expense Audit
✅ Find duplicate claims  
✅ Validate invoices  
✅ Check per-diem limits  

### Cross-Channel Analysis
✅ Correlate all datasets  
✅ Find anomalies  
✅ Risk scoring  

---

## 📁 Sample Data Format

### Budget CSV
```
project_id,project_name,amount,vendor,date,geolocation
P001,Project A,10000,Vendor X,2025-01-01,coordinates...
P002,Project B,5000,Vendor Y,2025-01-02,coordinates...
```

### Procurement CSV
```
tender_id,item,amount,bid_price,tax_compliant,documents_complete
T001,Software,10000,12000,true,true
T002,Hardware,5000,4000,true,false
```

### Expenses CSV
```
expense_id,staff_id,date,claimed_amount,invoice_number
E001,S001,2025-01-01,500,INV001
E002,S002,2025-01-02,300,INV002
```

---

## 🔧 Configuration

### `.env` File Options
```bash
# LLM Configuration
OPENAI_API_KEY=sk-your-key          # Get from OpenAI
OPENAI_MODEL=gpt-3.5-turbo          # or gpt-4

# Feature Flags
ENABLE_LLM_RESPONSES=true            # Use LLM for responses
ENABLE_LLM_SUMMARIES=true            # LLM summarizes analysis
ENABLE_FALLBACK=true                 # Fallback when LLM fails

# Environment
SAFARI_AI_ENV=production             # or development
```

---

## 📚 Documentation

- **COMPLETION_SUMMARY.md** - What was built & next steps
- **CHATBOT_README.md** - API documentation (300+ lines)
- **LLM_INTEGRATION_GUIDE.md** - LLM setup (400+ lines)
- **DEPLOYMENT_GUIDE.md** - Production deployment
- **ARCHITECTURE_DIAGRAMS.md** - System design
- **NEXT_ITERATION.md** - v2.0 roadmap (10 options!)

---

## 🚀 Next Steps

### Ready to Deploy?
See **DEPLOYMENT_GUIDE.md** for:
- Docker containerization
- Cloud deployment (AWS/GCP/Azure)
- CI/CD pipeline setup
- Production monitoring

### Want More Features?
See **NEXT_ITERATION.md** for 10 options:
- A: Database persistence
- B: Real-time alerts
- C: Admin dashboard
- D: Multi-tenant SaaS
- E: LLM fine-tuning
- F: Real APIs
- G: Mobile app
- H: Voice interface
- I: Advanced ML
- J: Quick wins bundle

### Need Help?
1. Check relevant documentation
2. Run verify_system.py for diagnostics
3. Review test files for examples
4. Check console logs for errors

---

## ✅ System Status

```
✓ Backend: FastAPI + 5 endpoints
✓ Frontend: Streamlit with file upload
✓ Domain Models: All 4 analyzers ready
✓ LLM: OpenAI integration (optional)
✓ Tests: All passing
✓ Documentation: Complete
✓ Ready for: Immediate deployment
```

---

## 🎯 Quick Commands

```bash
# Start everything
cd ~/Desktop/safari_ai
source .venv/bin/activate
# Terminal 1: Backend
cd backend && python main.py
# Terminal 2: Frontend
streamlit run frontend/5_AI_Chatbot.py

# Run tests
python test_chatbot.py
python test_brain_ai.py
python test_llm_integration.py
python verify_system.py

# View API documentation
# Open http://localhost:8000/docs (FastAPI Swagger UI)

# Stop servers
# Ctrl+C in each terminal
```

---

**You're all set! 🦁 Start building or deploying!**

Questions? Check the docs. Something not working? Run verify_system.py.

Ready for the next iteration? See NEXT_ITERATION.md 🚀

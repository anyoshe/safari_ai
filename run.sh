#!/bin/bash
# Quick start script for SAFARI AI Chatbot

echo "=================================================="
echo "   SAFARI AI Chatbot - Quick Start"
echo "=================================================="
echo ""

# Check if venv exists
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating..."
    python3 -m venv .venv
fi

# Activate venv
echo "✓ Activating virtual environment..."
source .venv/bin/activate

# Install/upgrade packages
echo "✓ Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo ""
echo "=================================================="
echo "   Choose how to run SAFARI AI:"
echo "=================================================="
echo ""
echo "1. Streamlit Chatbot UI (Recommended)"
echo "   → streamlit run frontend/5_AI_Chatbot.py"
echo ""
echo "2. FastAPI Backend Server"
echo "   → uvicorn backend.main:app --reload"
echo "   → Open browser to http://localhost:8000/docs"
echo ""
echo "3. Test Multi-turn Chatbot"
echo "   → python test_chatbot.py"
echo ""
echo "4. Test Legacy API"
echo "   → python test_brain_ai.py"
echo ""
echo "=================================================="
echo ""
read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo "🚀 Starting Streamlit Chatbot..."
        streamlit run frontend/5_AI_Chatbot.py
        ;;
    2)
        echo "🚀 Starting FastAPI Server..."
        echo "📖 Docs available at: http://localhost:8000/docs"
        uvicorn backend.main:app --reload
        ;;
    3)
        echo "🧪 Running chatbot tests..."
        python test_chatbot.py
        ;;
    4)
        echo "🧪 Running legacy API tests..."
        python test_brain_ai.py
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

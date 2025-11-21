# Ollama Setup Guide for SAFARI AI

SAFARI AI is now configured to use **Ollama** - a free, local LLM that runs on your machine with no API costs or internet requirements.

## Setup Steps

### 1. Download and Install Ollama
Visit https://ollama.ai and download the installer for your OS.

**For Linux (if installer doesn't work):**
```bash
curl https://ollama.ai/install.sh | sh
```

### 2. Pull a Model
Choose one of these models:

- **Mistral** (Recommended - Fast & Good quality) - 4GB
  ```bash
  ollama pull mistral
  ```

- **Llama 2** (Slightly slower, very capable) - 4GB
  ```bash
  ollama pull llama2
  ```

- **Neural Chat** (Lightweight) - 2GB
  ```bash
  ollama pull neural-chat
  ```

### 3. Start Ollama Server
Run in a terminal (keep it running):
```bash
ollama serve
```

You should see:
```
Listening on 127.0.0.1:11434
```

### 4. Verify SAFARI AI Can Connect
Run this in another terminal:
```bash
cd /home/anyoshe/Desktop/safari_ai
source venv/bin/activate
python3 verify_system.py
```

You should see:
```
✓ Ollama LLM enabled (model: mistral, URL: http://localhost:11434)
LLM Enabled: True
```

### 5. Test in Streamlit
Go to http://localhost:8501 and ask a general question like:
- "What is budgeting?"
- "Explain procurement"
- "How do I audit expenses?"

The chatbot should now give full LLM responses instead of just routing options!

## Configuration

Edit `.env` to customize:
```properties
# Use local Ollama (free)
LLM_PROVIDER=ollama
OLLAMA_API_URL=http://localhost:11434

# Or switch back to OpenAI (requires API key and payment)
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-...
```

## Troubleshooting

### "Cannot connect to Ollama"
- Make sure `ollama serve` is running in another terminal
- Check URL is `http://localhost:11434`
- Test with: `curl http://localhost:11434/api/tags`

### Slow responses
- Mistral is faster than Llama2
- Upgrade your GPU or use a smaller model
- Responses are cached, second calls are instant

### Out of memory
- Run only Mistral (smallest good model)
- Stop other applications
- Free up disk space

## Benefits Over OpenAI
✅ **Free** - No API costs ever  
✅ **Private** - Data never leaves your machine  
✅ **Offline** - Works without internet  
✅ **Fast** - Local inference (with GPU acceleration)  
✅ **Perfect for sensitive financial data** - ETIMS, PPRA validation stays private


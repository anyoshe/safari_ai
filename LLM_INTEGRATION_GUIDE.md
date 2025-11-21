# SAFARI AI - LLM Integration Guide

## Overview

SAFARI AI now includes **optional OpenAI GPT integration** for more conversational and intelligent responses. The system gracefully falls back to rule-based responses if the LLM is unavailable.

---

## Features

✅ **OpenAI GPT Integration**
- Uses GPT-3.5-turbo by default (cost-effective)
- Can switch to GPT-4 for better quality
- Conversational responses that understand context

✅ **Fallback Support**
- Works without OpenAI API key
- Rule-based responses when LLM unavailable
- No errors or disruptions

✅ **Smart Summarization**
- Uses LLM to explain analysis results naturally
- Generates actionable recommendations
- Professional financial language

✅ **Conversation Context**
- LLM sees full conversation history (last 10 turns)
- Understands previous context
- More natural multi-turn dialogue

---

## Setup Instructions

### Step 1: Get OpenAI API Key

1. Go to https://platform.openai.com
2. Sign up or log in
3. Navigate to **API keys** section
4. Click **Create new secret key**
5. Copy the key (save it somewhere safe)

### Step 2: Configure Environment

**Option A: Using .env file (Recommended)**

```bash
# Copy example file
cp .env.example .env

# Edit .env with your API key
nano .env
# Or use your editor: code .env

# Add your OpenAI API key:
OPENAI_API_KEY=sk-...your_key_here...
OPENAI_MODEL=gpt-3.5-turbo
```

**Option B: Using environment variable**

```bash
export OPENAI_API_KEY="sk-...your_key_here..."
export OPENAI_MODEL="gpt-3.5-turbo"

# Then run the app
streamlit run frontend/5_AI_Chatbot.py
```

### Step 3: Install Dependencies

```bash
pip install --upgrade openai python-dotenv
```

Or reinstall all requirements:
```bash
pip install -r requirements.txt
```

### Step 4: Verify Setup

```bash
python -c "
from backend.utils.llm_provider import get_llm
llm = get_llm()
if llm.is_available():
    print('✅ OpenAI LLM is configured and ready!')
else:
    print('⚠️  OpenAI LLM not configured. Using fallback responses.')
"
```

---

## Usage

### Automatic Integration

The LLM is automatically used:

1. **Conversational Responses**
   - When you ask general questions
   - "What can you help with?"
   - "Explain budget inflation"

2. **Analysis Explanations**
   - When domain models return results
   - "What does this mean for us?"
   - "What should we do about this?"

3. **Multi-turn Context**
   - Follow-up questions reference previous context
   - System remembers conversation history
   - Natural, flowing dialogue

### Example Conversation with LLM

```
USER: "Hi, what can you help me with?"
ASSISTANT: "Hello! I'm SAFARI AI, your intelligent financial analysis assistant. 
I specialize in helping organizations manage financial risks through:

1. Budget Analysis - Detect cost inflation, duplicates, and location issues
2. Procurement Review - Identify overpriced bids and vendor compliance gaps
3. Expense Auditing - Find duplicate claims and per-diem violations
4. Cross-Channel Analysis - Correlate data to find systemic issues

What would you like me to analyze?"

USER: "Analyze our budget"
ASSISTANT: "I'll analyze your budget data now. Based on the results:

✓ No duplicate projects detected
✓ All costs are within PPRA benchmarks
✓ All locations are valid

Your budget looks healthy overall. No immediate concerns identified.
Would you like me to review your tenders or expenses?"

USER: "What about potential risks?"
ASSISTANT: "Good question. While no immediate issues were found, here are some
preventive measures to consider:

1. Regular PPRA benchmark reviews
2. Monthly budget vs. actual reconciliation
3. Cross-channel correlation to spot patterns

Would you like me to cross-check your budget against procurement and expenses?"
```

vs. **Without LLM** (Fallback):

```
USER: "Hi, what can you help me with?"
ASSISTANT: "I'm SAFARI AI. I can help with:
1. Budget Analysis
2. Procurement Analysis
3. Expense Analysis
4. Cross-Channel Analysis
Just upload your data files. What would you like to do?"
```

---

## Configuration Options

### Models Available

```python
# Cost-effective (recommended for testing)
OPENAI_MODEL=gpt-3.5-turbo

# Better quality (recommended for production)
OPENAI_MODEL=gpt-4

# Fast turbo version
OPENAI_MODEL=gpt-4-turbo-preview

# Oldest stable version
OPENAI_MODEL=gpt-3.5-turbo-16k
```

### Fallback Behavior

The system automatically falls back to rule-based responses if:
- ❌ API key not configured
- ❌ API key is invalid
- ❌ API rate limit exceeded
- ❌ Network error or timeout
- ❌ OpenAI service is down

**No errors will be shown to users** - fallback responses are seamless.

---

## Cost Estimation

### Pricing (as of Nov 2025)

**GPT-3.5-turbo**:
- $0.0015 per 1K input tokens
- $0.002 per 1K output tokens
- ~200 tokens per message

**Estimate**: ~$0.001 per conversation turn
- 1,000 turns = ~$1
- 100,000 turns = ~$100/month

**GPT-4**:
- $0.03 per 1K input tokens
- $0.06 per 1K output tokens

**Estimate**: ~$0.015 per conversation turn
- 1,000 turns = ~$15
- 100,000 turns = ~$1,500/month

### Cost Control Tips

1. Use GPT-3.5-turbo (10x cheaper than GPT-4)
2. Disable LLM for known queries (internal tools)
3. Use response caching/memoization
4. Monitor API usage in OpenAI dashboard

---

## Monitoring & Debugging

### Check LLM Status

```python
from backend.utils.llm_provider import get_llm

llm = get_llm()
print(f"LLM Available: {llm.is_available()}")
print(f"Model: {llm.model}")
print(f"API Key Set: {'Yes' if llm.api_key else 'No'}")
```

### Test LLM Response

```python
history = [
    {"role": "user", "content": "What's your name?"},
]

response = llm.generate_response(
    user_message="Tell me about financial analysis",
    conversation_history=history,
    max_tokens=200
)

print(response)
```

### View API Usage

1. Go to https://platform.openai.com/account/usage/overview
2. Check usage by model
3. View costs and limits
4. Set up alerts for overage

### Troubleshooting

**Issue**: "Invalid API key"
```bash
# Verify your API key format
# Should start with "sk-"
# Check for typos or extra spaces

# Try regenerating the key in OpenAI dashboard
```

**Issue**: "Rate limit exceeded"
```bash
# OpenAI limits requests per minute
# Add backoff retry logic or reduce request frequency
# Upgrade your OpenAI account tier
```

**Issue**: "API Error: model gpt-4 not available"
```bash
# GPT-4 requires paid account
# Switch to gpt-3.5-turbo or upgrade your account
OPENAI_MODEL=gpt-3.5-turbo
```

**Issue**: "No module named openai"
```bash
# Install the package
pip install --upgrade openai
```

---

## Advanced Usage

### Custom System Prompt

```python
from backend.brain.agent import SafariBrainAI

brain = SafariBrainAI()

custom_prompt = """
You are a strict financial auditor. Be thorough and highlight all risks.
Focus on compliance and fraud prevention.
"""

response = brain.chat(
    session_id="auditor_001",
    user_message="Analyze this budget",
    budget_df=data,
    system_prompt=custom_prompt
)
```

### Disable LLM for Specific Queries

```python
# Use rule-based response instead of LLM
from backend.utils.llm_provider import LLMProvider

llm = LLMProvider(api_key=None)  # No key = fallback always
response = llm.generate_response(...)
```

### Batch Analysis with LLM

```python
# Analyze multiple datasets with LLM explanations
for budget in budgets:
    result = brain.chat(
        session_id=f"batch_{i}",
        user_message="Analyze this budget",
        budget_df=budget
    )
    print(result['response']['summary'])
```

---

## Performance Optimization

### Token Limiting

LLM automatically:
- Limits conversation history to last 10 turns (avoid token explosion)
- Uses temperature=0.7 (balanced response)
- Limits max_tokens to 400-500 (reasonable response length)

### Response Caching

```python
# Add to agent.py for production
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_llm_response(message_hash):
    # Cache repeated questions
    return llm.generate_response(...)
```

### Async Calls

```python
# For high-load scenarios
import asyncio
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=4)

async def chat_async(session_id, message, **kwargs):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        executor,
        lambda: brain.chat(session_id, message, **kwargs)
    )
    return result
```

---

## Production Deployment

### Before Going Live

- [ ] Test with GPT-3.5-turbo (cheaper)
- [ ] Set up API usage monitoring
- [ ] Configure rate limiting
- [ ] Add error logging
- [ ] Set up cost alerts in OpenAI
- [ ] Test fallback behavior
- [ ] Document API key rotation

### In Production

```bash
# Use environment variable (never hardcode API key)
export OPENAI_API_KEY="sk-..."

# Monitor usage
python -c "
import os
from backend.utils.llm_provider import get_llm
llm = get_llm()
print(f'LLM Status: {\"Enabled\" if llm.is_available() else \"Disabled\"}')
"

# Set up logging
ENABLE_DEBUG_LOGGING=true
```

---

## Privacy & Security

✅ **Data Handling**
- Conversation data sent to OpenAI
- Review OpenAI privacy policy
- Don't include sensitive PII
- Consider data residency requirements

✅ **API Key Security**
- Never commit API keys to git
- Use environment variables
- Rotate keys regularly
- Use OpenAI org/project isolation

✅ **Compliance**
- For GDPR/HIPAA: Review OpenAI's compliance
- Consider on-premise LLM alternatives (Llama 2, etc.)
- Document data processing flow

---

## Alternatives to OpenAI

If you prefer not to use OpenAI:

**Option 1: Anthropic Claude**
- Similar integration pattern
- Different pricing
- Strong performance

**Option 2: Open-Source Models**
- Llama 2, Mistral, etc.
- Local deployment
- No API costs

**Option 3: Google Vertex AI**
- PaLM 2, Gemini
- Google Cloud integration
- Enterprise features

To implement alternatives, modify `backend/utils/llm_provider.py`:

```python
# Example: Anthropic Claude
import anthropic

def _anthropic_response(self, ...):
    client = anthropic.Anthropic(api_key=self.api_key)
    message = client.messages.create(...)
    return message.content[0].text
```

---

## FAQ

**Q: Is LLM integration mandatory?**
A: No! The system works perfectly without it. LLM is optional for better responses.

**Q: What happens if my API key is invalid?**
A: The system detects this and automatically uses fallback responses. No errors.

**Q: How much data is sent to OpenAI?**
A: Only the current message, last 10 conversation turns, and analysis results.

**Q: Can I use a different LLM?**
A: Yes! Modify `backend/utils/llm_provider.py` to use any API.

**Q: Is conversation data stored by OpenAI?**
A: Yes, OpenAI stores API calls per their policy. Not by default for business customers.

**Q: How do I reduce costs?**
A: Use GPT-3.5-turbo, implement caching, or use open-source models locally.

---

## Support

- **OpenAI API Docs**: https://platform.openai.com/docs
- **OpenAI Support**: https://help.openai.com
- **This Guide**: `LLM_INTEGRATION_GUIDE.md`

---

**Ready to use LLM?** 🚀

1. Get API key from OpenAI
2. Set `OPENAI_API_KEY` in `.env`
3. Run app normally
4. System uses LLM automatically!

**All done!** Your chatbot is now more intelligent and conversational. 🎉

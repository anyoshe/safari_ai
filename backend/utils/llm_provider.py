"""
LLM Integration Module for SAFARI AI
Provides OpenAI GPT and Ollama integration with fallback responses.
"""

import os
from typing import Optional, List, Dict
import logging
import requests

logger = logging.getLogger(__name__)


class LLMProvider:
    """
    Wrapper for LLM integration (OpenAI or Ollama) with fallback support.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo", provider: str = None):
        """
        Initialize LLM provider.
        
        Args:
            api_key: OpenAI API key (from env if not provided)
            model: Model to use (gpt-3.5-turbo, gpt-4, mistral, llama2, etc.)
            provider: "openai", "ollama", or None (auto-detect)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.provider_type = provider or os.getenv("LLM_PROVIDER", "ollama")
        self.ollama_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
        self.enabled = False
        self.client = None
        
        # Try Ollama first (preferred - free & local)
        if self.provider_type == "ollama" or self.provider_type == "auto":
            if self._init_ollama():
                return
        
        # Fall back to OpenAI
        if self.api_key:
            self._init_openai()
        else:
            logger.info("⚠ No LLM provider configured. Using fallback responses.")

    def _init_ollama(self) -> bool:
        """Initialize Ollama local LLM."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m["name"].split(":")[0] for m in models]
                
                if "mistral" in model_names:
                    self.model = "mistral"
                elif "llama2" in model_names:
                    self.model = "llama2"
                elif model_names:
                    self.model = model_names[0]
                else:
                    logger.warning("⚠ Ollama has no models. Please run: ollama pull mistral")
                    return False
                
                self.provider_type = "ollama"
                self.enabled = True
                logger.info(f"✓ Ollama LLM enabled (model: {self.model}, URL: {self.ollama_url})")
                return True
        except Exception as e:
            logger.debug(f"Ollama not available: {e}")
            return False

    def _init_openai(self):
        """Initialize OpenAI LLM."""
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
            self.provider_type = "openai"
            self.enabled = True
            logger.info(f"✓ OpenAI LLM enabled (model: {self.model})")
        except Exception as e:
            logger.warning(f"⚠ OpenAI initialization failed: {e}. Using fallback.")
            self.enabled = False

    def generate_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: str = None,
        max_tokens: int = 500
    ) -> str:
        """
        Generate response using LLM or fallback.
        
        Args:
            user_message: Current user message
            conversation_history: Full conversation history
            system_prompt: System context/instructions
            max_tokens: Max response length
            
        Returns:
            Generated response text
        """
        if not self.enabled:
            return self._fallback_response(user_message, conversation_history)
        
        try:
            if self.provider_type == "ollama":
                return self._ollama_response(
                    user_message,
                    conversation_history,
                    system_prompt,
                    max_tokens
                )
            else:
                return self._openai_response(
                    user_message,
                    conversation_history,
                    system_prompt,
                    max_tokens
                )
        except Exception as e:
            logger.error(f"LLM error: {e}. Falling back.")
            return self._fallback_response(user_message, conversation_history)

    def _openai_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int
    ) -> str:
        """Call OpenAI API."""
        from openai import OpenAI
        
        client = OpenAI(api_key=self.api_key)
        
        # Build system prompt
        if not system_prompt:
            system_prompt = (
                "You are SAFARI AI, a helpful financial analysis assistant. "
                "Help users analyze budgets, procurement, expenses, and identify risks. "
                "Be conversational, friendly, and professional. "
                "When discussing analysis results, be clear about findings and recommendations."
            )
        
        # Prepare messages for API
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (last 10 turns to avoid token limit)
        for msg in conversation_history[-10:]:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
            top_p=0.9
        )
        
        return response.choices[0].message.content

    def _ollama_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int
    ) -> str:
        """Call Ollama local LLM API."""
        # Build system prompt
        if not system_prompt:
            system_prompt = (
                "You are SAFARI AI, a helpful financial analysis assistant. "
                "Help users analyze budgets, procurement, expenses, and identify risks. "
                "Be conversational, friendly, and professional. "
                "When discussing analysis results, be clear about findings and recommendations."
            )
        
        # Format messages for Ollama
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (last 10 turns)
        for msg in conversation_history[-10:]:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # Call Ollama API
        try:
            response = requests.post(
                f"{self.ollama_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": max_tokens
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get("message", {}).get("content", "")
            else:
                logger.error(f"Ollama error: {response.status_code} - {response.text}")
                raise Exception(f"Ollama API error: {response.status_code}")
        
        except requests.exceptions.ConnectionError:
            raise Exception(
                "Cannot connect to Ollama. "
                "Please ensure Ollama is running: ollama serve"
            )

    def _openai_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int
    ) -> str:
        """Call OpenAI API."""
        from openai import OpenAI
        
        client = OpenAI(api_key=self.api_key)
        
        # Build system prompt
        if not system_prompt:
            system_prompt = (
                "You are SAFARI AI, a helpful financial analysis assistant. "
                "Help users analyze budgets, procurement, expenses, and identify risks. "
                "Be conversational, friendly, and professional. "
                "When discussing analysis results, be clear about findings and recommendations."
            )
        
        # Prepare messages for API
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history (last 10 turns to avoid token limit)
        for msg in conversation_history[-10:]:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
            top_p=0.9
        )
        
        return response.choices[0].message.content

    def _fallback_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]]
    ) -> str:
        """
        Generate response without LLM using rule-based logic.
        """
        msg_lower = user_message.lower()
        
        # Budget context
        if any(w in msg_lower for w in ["budget", "cost", "inflat", "duplicate"]):
            return (
                "Based on budget analysis, I can help you identify:\n\n"
                "• **Inflated costs** - Items exceeding PPRA benchmarks\n"
                "• **Duplicate projects** - Same projects listed multiple times\n"
                "• **Location issues** - Invalid or missing location data\n\n"
                "What specific budget concerns would you like to explore?"
            )
        
        # Procurement context
        if any(w in msg_lower for w in ["tender", "procurement", "bid", "vendor", "supplier"]):
            return (
                "For procurement analysis, I can check:\n\n"
                "• **Overpriced bids** - Bids exceeding fair market value\n"
                "• **Vendor compliance** - Tax and documentation status\n"
                "• **Missing documents** - Required paperwork gaps\n\n"
                "Which procurement issues would you like me to review?"
            )
        
        # Expense context
        if any(w in msg_lower for w in ["expense", "claim", "reimburse", "travel", "cost"]):
            return (
                "I can audit expenses for:\n\n"
                "• **Duplicate claims** - Same expense claimed multiple times\n"
                "• **Invalid invoices** - ETIMS validation failures\n"
                "• **Per-diem violations** - Claims exceeding daily limits\n\n"
                "What expense concerns should I analyze?"
            )
        
        # Cross-channel context
        if any(w in msg_lower for w in ["cross", "correlate", "compare", "all", "overall"]):
            return (
                "Cross-channel analysis identifies:\n\n"
                "• **Budget-Tender mismatches** - Inconsistencies between planned and bid amounts\n"
                "• **Travel-Expense anomalies** - Suspicious expense patterns\n"
                "• **Risk scores** - Overall financial compliance health\n\n"
                "Would you like me to correlate your datasets?"
            )
        
        # Help/info
        if any(w in msg_lower for w in ["help", "what can", "how", "features", "capabilities"]):
            return (
                "I'm SAFARI AI, your financial analysis assistant. I help with:\n\n"
                "1. **Budget Analysis** - Check for cost inflation and duplicates\n"
                "2. **Procurement Review** - Validate bids and vendor compliance\n"
                "3. **Expense Audit** - Find duplicate claims and violations\n"
                "4. **Cross-Channel Analysis** - Correlate all three datasets\n\n"
                "Upload your CSV files and ask me to analyze them. What would you like to do?"
            )
        
        # Greeting
        if any(w in msg_lower for w in ["hi", "hello", "hey", "greet"]):
            return (
                "Hello! I'm SAFARI AI, your intelligent financial analysis assistant. "
                "I can help you analyze budgets, procurement data, and expenses. "
                "Would you like to upload some data or learn about my capabilities?"
            )
        
        # Fallback generic response
        return (
            f"You asked: '{user_message[:50]}...'\n\n"
            "I can help with budget analysis, procurement review, expense auditing, "
            "and cross-channel correlation. "
            "Would you like me to analyze your financial data? "
            "Type 'help' to see all options."
        )

    def summarize_analysis(
        self,
        analysis_type: str,
        findings: Dict,
        user_question: str = None
    ) -> str:
        """
        Use LLM to generate human-friendly summary of analysis.
        
        Args:
            analysis_type: "budget", "procurement", "expense", or "cross"
            findings: Raw analysis results dict
            user_question: Original user question for context
            
        Returns:
            Summarized findings
        """
        if not self.enabled:
            return self._fallback_summary(analysis_type, findings)
        
        try:
            prompt = self._build_summary_prompt(analysis_type, findings, user_question)
            
            if self.provider_type == "ollama":
                response = requests.post(
                    f"{self.ollama_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": [
                            {
                                "role": "system",
                                "content": "You are a financial analysis expert. Summarize findings clearly and concisely."
                            },
                            {"role": "user", "content": prompt}
                        ],
                        "stream": False,
                        "options": {
                            "temperature": 0.5,
                            "num_predict": 300
                        }
                    },
                    timeout=60
                )
                
                if response.status_code == 200:
                    return response.json().get("message", {}).get("content", "")
                else:
                    logger.error(f"Ollama summary error: {response.status_code}")
                    return self._fallback_summary(analysis_type, findings)
            else:
                from openai import OpenAI
                client = OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a financial analysis expert. Summarize findings clearly and concisely."
                        },
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=300,
                    temperature=0.5
                )
                
                return response.choices[0].message.content
        
        except Exception as e:
            logger.error(f"Summary generation error: {e}")
            return self._fallback_summary(analysis_type, findings)

    def _build_summary_prompt(
        self,
        analysis_type: str,
        findings: Dict,
        user_question: Optional[str]
    ) -> str:
        """Build prompt for analysis summarization."""
        import json
        
        findings_str = json.dumps(findings, default=str, indent=2)
        
        prompt = f"""
        Analysis Type: {analysis_type}
        {f'User Question: {user_question}' if user_question else ''}
        
        Analysis Results:
        {findings_str}
        
        Provide a clear, professional summary of the findings highlighting:
        - Key issues identified
        - Risk level (low/medium/high)
        - Recommended actions
        
        Keep it concise (3-5 sentences max).
        """
        
        return prompt.strip()

    def _fallback_summary(self, analysis_type: str, findings: Dict) -> str:
        """Generate fallback summary without LLM."""
        summaries = {
            "budget": f"Budget analysis found {len(findings.get('inflated', []))} inflated items and {len(findings.get('duplicates', []))} duplicates.",
            "procurement": f"Procurement review identified {len(findings.get('overpriced', []))} overpriced bids.",
            "expense": f"Expense audit detected {len(findings.get('over_claims', []))} per-diem violations.",
            "cross": "Cross-channel analysis complete. Check details for mismatches."
        }
        
        return summaries.get(analysis_type, "Analysis complete. Review results above.")

    def is_available(self) -> bool:
        """Check if LLM is available."""
        return self.enabled


# Global LLM instance
_llm_provider: Optional[LLMProvider] = None


def init_llm(api_key: Optional[str] = None, model: str = "gpt-3.5-turbo") -> LLMProvider:
    """Initialize and return global LLM provider."""
    global _llm_provider
    _llm_provider = LLMProvider(api_key, model)
    return _llm_provider


def get_llm() -> LLMProvider:
    """Get global LLM provider (initialize if needed)."""
    global _llm_provider
    if _llm_provider is None:
        _llm_provider = LLMProvider()
    return _llm_provider

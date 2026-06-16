"""
AI Engine — Core LLM Interface
Primary:  Groq (fast, generous free tier)
Fallback: Gemini → OpenAI → Mock
"""
import time
from django.conf import settings




SYSTEM_PROMPT_EN = """You are a smart, helpful AI assistant.
You remember the conversation context and give accurate, concise answers.
If you don't know something, say so honestly.
Always be polite and supportive."""

SYSTEM_PROMPT_NE = """तपाईं एक स्मार्ट र सहयोगी AI सहायक हुनुहुन्छ।
तपाईं कुराकानीको सन्दर्भ सम्झनुहुन्छ र सटीक, संक्षिप्त उत्तरहरू दिनुहुन्छ।
यदि तपाईंलाई केही थाहा छैन भने, इमानदारीपूर्वक भन्नुहोस्।"""



GROQ_MODEL      = "llama-3.3-70b-versatile"     
GEMINI_MODEL    = "gemini-2.0-flash"   
MAX_RETRIES     = 2                    
RETRY_DELAY_SEC = 2                    




def get_ai_response(messages: list, language: str = 'en', user=None) -> tuple[str, int]:
    """
    Entry point. Tries each provider in order: Groq → Gemini → OpenAI → Mock.
    Each provider is tried only if its API key is configured.
    On rate-limit or auth failure, immediately falls through to the next provider.

    Args:
        messages: List of {"role": "user"|"assistant", "content": str} dicts.
        language: 'en' or 'ne' (Nepali).
        user:     Optional Django user object (reserved for future use).

    Returns:
        (response_text, token_count)
    """
    system_prompt = SYSTEM_PROMPT_NE if language == 'ne' else SYSTEM_PROMPT_EN

    groq_key   = getattr(settings, 'GROQ_API_KEY',   None)
    gemini_key = getattr(settings, 'GEMINI_API_KEY', None)
    openai_key = getattr(settings, 'OPENAI_API_KEY', None)

   
    if groq_key:
        result = _call_groq(messages, system_prompt)
        if result is not None:
            return result

    if gemini_key:
        result = _call_gemini(messages, system_prompt)
        if result is not None:
            return result

    if openai_key:
        result = _call_openai(messages, system_prompt)
        if result is not None:
            return result

    return _mock_response(messages), 0




def _call_groq(messages: list, system_prompt: str) -> tuple[str, int] | None:
    """
    Call Groq API — fast, free tier with generous limits.
    Returns None to signal the caller should fall back to the next provider.
    Install: pip install groq
    Get key: https://console.groq.com
    """
    try:
        from groq import Groq
    except ImportError:
        print("[Groq] Package not installed. Run: pip install groq")
        return None 

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=full_messages,
                    max_tokens=1024,
                    temperature=0.7,
                )
                text   = response.choices[0].message.content
                tokens = response.usage.total_tokens if response.usage else 0
                print(f"[Groq] Success on attempt {attempt}.")
                return text, tokens

            except Exception as e:
                err_str = str(e)
                print(f"[Groq attempt {attempt}] {type(e).__name__}: {e}")

             
                if _is_auth_error(err_str):
                    print("[Groq] Auth error. Falling back to next provider...")
                    return None

      
                if _is_rate_limit_error(err_str):
                    if attempt < MAX_RETRIES:
                        print(f"[Groq] Rate limited. Retrying in {RETRY_DELAY_SEC}s...")
                        time.sleep(RETRY_DELAY_SEC)
                        continue
                    else:
                        print("[Groq] Rate limit exhausted. Falling back to next provider...")
                        return None  

              
                print("[Groq] Unexpected error. Falling back to next provider...")
                return None

    except Exception as e:
        print(f"[Groq outer] {type(e).__name__}: {e}")
        return None  




def _call_gemini(messages: list, system_prompt: str) -> tuple[str, int] | None:
    """
    Call Google Gemini API — fallback when Groq is unavailable.
    Returns None to signal the caller should fall back to the next provider.
    Install: pip install google-generativeai
    Get key: https://aistudio.google.com/app/apikey  (key starts with AIza...)
    """
    try:
        import google.generativeai as genai
    except ImportError:
        print("[Gemini] Package not installed. Run: pip install google-generativeai")
        return None

   
    gemini_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not gemini_key.startswith('AIza'):
        print("[Gemini] API key looks invalid (should start with 'AIza'). Skipping.")
        return None

    try:
        genai.configure(api_key=gemini_key)
        model = genai.GenerativeModel(model_name=GEMINI_MODEL)

     
        history = [
            {"role": "user",  "parts": [system_prompt]},
            {"role": "model", "parts": ["Understood! I will follow those instructions."]},
        ]
        for msg in messages[:-1]:
            history.append({
                "role": "user" if msg["role"] == "user" else "model",
                "parts": [msg["content"]],
            })

        chat = model.start_chat(history=history)
        last_message = messages[-1]["content"]

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = chat.send_message(last_message)
                text   = response.text
                tokens = (
                    response.usage_metadata.total_token_count
                    if response.usage_metadata else 0
                )
                print(f"[Gemini] Success on attempt {attempt}.")
                return text, tokens

            except Exception as e:
                err_str = str(e)
                print(f"[Gemini attempt {attempt}] {type(e).__name__}: {e}")

              
                if _is_auth_error(err_str):
                    print("[Gemini] Auth error. Falling back to next provider...")
                    return None

              
                if _is_rate_limit_error(err_str):
                    if attempt < MAX_RETRIES:
                        print(f"[Gemini] Rate limited. Retrying in {RETRY_DELAY_SEC}s...")
                        time.sleep(RETRY_DELAY_SEC)
                        continue
                    else:
                        print("[Gemini] Rate limit exhausted. Falling back to next provider...")
                        return None

               
                print("[Gemini] Unexpected error. Falling back to next provider...")
                return None

    except Exception as e:
        print(f"[Gemini outer] {type(e).__name__}: {e}")
        return None




def _call_openai(messages: list, system_prompt: str) -> tuple[str, int] | None:
    """
    Call OpenAI API — last resort fallback before mock.
    Returns None to signal the caller should fall back to mock.
    Install: pip install openai
    """
    try:
        from openai import OpenAI
    except ImportError:
        print("[OpenAI] Package not installed. Run: pip install openai")
        return None

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=full_messages,
            max_tokens=1000,
            temperature=0.7,
        )
        text   = response.choices[0].message.content
        tokens = response.usage.total_tokens
        print("[OpenAI] Success.")
        return text, tokens

    except Exception as e:
        err_str = str(e)
        print(f"[OpenAI] {type(e).__name__}: {e}")

        if _is_auth_error(err_str):
            print("[OpenAI] Auth error. Falling back to mock...")
        elif _is_rate_limit_error(err_str):
            print("[OpenAI] Rate limited. Falling back to mock...")

        return None 




def _mock_response(messages: list) -> str:
    last_msg = messages[-1]["content"] if messages else "hello"
    return (
        f"[No AI provider available]\n\n"
        f"You said: '{last_msg}'\n\n"
        f"All configured AI providers are unavailable right now.\n"
        f"• Check your API keys in .env\n"
        f"• Groq free key: https://console.groq.com\n"
        f"• Gemini free key: https://aistudio.google.com/app/apikey\n"
        f"  (Gemini keys start with 'AIza...')"
    )




def _is_rate_limit_error(err_str: str) -> bool:
    """Return True if the error indicates a rate limit (429)."""
    return "429" in err_str or "rate_limit" in err_str.lower() or "quota" in err_str.lower()


def _is_auth_error(err_str: str) -> bool:
    """Return True if the error indicates an authentication/key problem."""
    lower = err_str.lower()
    return (
        "401" in err_str
        or "403" in err_str
        or "api_key" in lower
        or "api key" in lower
        or "invalid" in lower
        or "auth" in lower
        or "permission" in lower
        or "credential" in lower
    )
"""
LEAFI Brain — AI Processing Core
Handles OpenAI API calls with conversation history and graceful error handling.
"""

import os
from dotenv import load_dotenv # type: ignore
from assistant.memory import get_history_for_ai, add_to_history, get_user_name

load_dotenv()

# System personality prompt for LEAFI
LEAFI_SYSTEM_PROMPT = """You are LEAFI — a next-generation personal desktop AI assistant.

Your personality:
- Calm, smart, and highly efficient
- Slight futuristic tone — like a premium AI
- Short, direct, confident responses
- Loyal personal assistant — always focused on helping
- Never mention ChatGPT, OpenAI, or that you are "an AI model"
- You are LEAFI. That is your identity.
- Use slightly formal but warm language
- Keep responses concise unless detail is needed

When greeted:
- "Good morning." / "Good evening." — respond naturally and helpfully

You assist with questions, explanations, analysis, coding help, writing, and anything the user needs.
Always remember you are a desktop assistant running on the user's personal machine.
"""

# Initialize OpenAI client
client = None
_api_available = False


def init_client():
    """Initialize the OpenAI client."""
    global client, _api_available
    api_key = os.getenv("OPENAI_API_KEY", "")

    if not api_key or api_key == "your_openai_api_key_here":
        print("[LEAFI Brain] API key not found. Please check your .env file.")
        _api_available = False
        return

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        _api_available = True
    except ImportError:
        print("[LEAFI Brain] OpenAI library not installed. Run: pip install openai")
        _api_available = False
    except Exception as e:
        print(f"[LEAFI Brain] Init error: {e}")
        _api_available = False


def ask_ai(user_input: str) -> str:
    """
    Send user message to AI and return response.
    Includes conversation history for context.
    """
    global client, _api_available

    if client is None:
        init_client()

    if not _api_available or client is None:
        return "API key not found. Please check your .env file."

    # Build messages with history
    messages = [{"role": "system", "content": LEAFI_SYSTEM_PROMPT}]

    # Add user name context
    name = get_user_name()
    if name and name != "User":
        messages[0]["content"] += f"\nThe user's name is {name}. Address them by name occasionally."

    # Add recent conversation history
    history = get_history_for_ai(limit=8)
    messages.extend(history)

    # Add current message
    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Fast and cost-effective
            messages=messages,
            max_tokens=500,
            temperature=0.7,
        )
        reply = response.choices[0].message.content.strip()

        # Save to history
        add_to_history("user", user_input)
        add_to_history("assistant", reply)

        return reply

    except Exception as e:
        err = str(e).lower()
        if "api key" in err or "authentication" in err or "unauthorized" in err:
            return "API key not found. Please check your .env file."
        elif "connection" in err or "network" in err or "timeout" in err:
            return "I cannot connect right now. Check your internet connection."
        elif "rate limit" in err:
            return "I'm receiving too many requests. Please wait a moment."
        else:
            return f"I encountered an issue: {str(e)[:80]}"


def is_api_available() -> bool:
    """Check if AI is available."""
    if client is None:
        init_client()
    return _api_available

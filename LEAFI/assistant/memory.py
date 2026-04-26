"""
LEAFI Memory System
Stores user info, preferences, and conversation history in JSON.
"""

import json
import os
from datetime import datetime

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "..", "leafi_memory.json")

# Default memory structure
DEFAULT_MEMORY = {
    "user_name": None,
    "favorite_apps": [],
    "projects": [],
    "tasks": [],
    "settings": {},
    "conversation_history": [],
    "custom_facts": {}
}


def load_memory() -> dict:
    """Load memory from JSON file."""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return DEFAULT_MEMORY.copy()
    return DEFAULT_MEMORY.copy()


def save_memory(memory: dict):
    """Save memory to JSON file."""
    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f, indent=2)
    except Exception as e:
        print(f"[LEAFI Memory] Save error: {e}")


def remember(key: str, value):
    """Store a key-value fact in memory."""
    mem = load_memory()
    mem["custom_facts"][key] = value
    save_memory(mem)


def recall(key: str):
    """Recall a stored fact."""
    mem = load_memory()
    return mem["custom_facts"].get(key, None)


def set_user_name(name: str):
    mem = load_memory()
    mem["user_name"] = name
    save_memory(mem)


def get_user_name() -> str:
    mem = load_memory()
    return mem["user_name"] or "User"


def add_to_history(role: str, content: str):
    """Add a message to conversation history (keep last 20)."""
    mem = load_memory()
    mem["conversation_history"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })
    # Keep only last 20 entries
    mem["conversation_history"] = mem["conversation_history"][-20:]
    save_memory(mem)


def get_history_for_ai(limit: int = 10) -> list:
    """Return recent history in OpenAI message format."""
    mem = load_memory()
    recent = mem["conversation_history"][-limit:]
    return [{"role": m["role"], "content": m["content"]} for m in recent]


def get_last_query() -> str:
    """Return the last user query."""
    mem = load_memory()
    history = mem["conversation_history"]
    for msg in reversed(history):
        if msg["role"] == "user":
            return msg["content"]
    return "No previous queries found."


def parse_remember_command(text: str) -> str:
    """Parse natural language remember commands."""
    text_lower = text.lower()

    # "remember my name is X"
    if "my name is" in text_lower:
        name = text.split("my name is", 1)[-1].strip().split()[0].capitalize()
        set_user_name(name)
        return f"Got it. I'll remember your name is {name}."

    # "remember my project is X"
    if "my project is" in text_lower:
        project = text.split("my project is", 1)[-1].strip()
        remember("current_project", project)
        return f"Noted. Your project is {project}."

    # "remember X"
    if text_lower.startswith("remember "):
        fact = text[9:].strip()
        remember(f"fact_{datetime.now().strftime('%H%M%S')}", fact)
        return f"Remembered: {fact}"

    return "I've stored that in my memory."


def parse_recall_command(text: str) -> str:
    """Parse natural language recall commands."""
    text_lower = text.lower()

    if "my name" in text_lower:
        name = get_user_name()
        return f"Your name is {name}."

    if "my project" in text_lower:
        proj = recall("current_project")
        return f"Your project is {proj}." if proj else "I don't have a project stored yet."

    if "last" in text_lower or "before" in text_lower or "previous" in text_lower:
        last = get_last_query()
        return f"Your last query was: \"{last}\""

    return "Let me check my memory... I don't have that specific detail stored."

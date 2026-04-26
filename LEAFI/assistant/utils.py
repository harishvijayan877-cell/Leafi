"""
LEAFI Utilities
Helper functions used across the system.
"""

import datetime
import platform
import os


def get_greeting() -> str:
    """Return time-appropriate greeting."""
    hour = datetime.datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 17:
        return "Good afternoon"
    else:
        return "Good evening"


def is_windows() -> bool:
    return platform.system().lower() == "windows"


def clean_text(text: str) -> str:
    """Remove extra whitespace from text."""
    return " ".join(text.split())


def truncate(text: str, max_len: int = 200) -> str:
    """Truncate long text for display."""
    return text[:max_len] + "..." if len(text) > max_len else text


def format_response(text: str) -> str:
    """Clean up AI response for TTS (remove markdown symbols)."""
    import re
    # Remove markdown
    text = re.sub(r'\*+', '', text)
    text = re.sub(r'#+\s*', '', text)
    text = re.sub(r'`+', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    return text.strip()

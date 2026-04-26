"""
LEAFI Voice System
Text-to-speech using pyttsx3. Runs in a background thread.
"""

import pyttsx3
import threading
import os

# Voice engine (initialized once)
_engine = None
_lock = threading.Lock()
_speaking = False


def _init_engine():
    """Initialize the TTS engine."""
    global _engine
    try:
        _engine = pyttsx3.init()
        rate = int(os.getenv("LEAFI_VOICE_RATE", "175"))
        volume = float(os.getenv("LEAFI_VOICE_VOLUME", "1.0"))
        _engine.setProperty("rate", rate)
        _engine.setProperty("volume", volume)

        # Try to use a better voice if available
        voices = _engine.getProperty("voices")
        if voices:
            # Prefer English voice
            for v in voices:
                if "english" in v.name.lower() or "en" in v.id.lower():
                    _engine.setProperty("voice", v.id)
                    break
    except Exception as e:
        print(f"[LEAFI Voice] Engine init error: {e}")
        _engine = None


def speak(text: str, on_start=None, on_end=None):
    """
    Speak text asynchronously.
    on_start: callback when speech begins
    on_end: callback when speech ends
    """
    global _speaking

    def _run():
        global _engine, _speaking
        with _lock:
            if _engine is None:
                _init_engine()
            if _engine is None:
                return

            try:
                _speaking = True
                if on_start:
                    on_start()
                _engine.say(text)
                _engine.runAndWait()
            except Exception as e:
                print(f"[LEAFI Voice] Speak error: {e}")
                # Reinitialize engine on error
                _engine = None
            finally:
                _speaking = False
                if on_end:
                    on_end()

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return t


def is_speaking() -> bool:
    return _speaking


def set_rate(rate: int):
    global _engine
    if _engine:
        _engine.setProperty("rate", rate)


def set_volume(vol: float):
    global _engine
    if _engine:
        _engine.setProperty("volume", vol)

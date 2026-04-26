"""
LEAFI — Personal AI Desktop Assistant
Entry point. Launches GUI or terminal mode.

Usage:
  python main.py         → GUI mode (default)
  python main.py --cli   → Terminal mode
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# ─── ASCII Banner ──────────────────────────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║        L  E  A  F  I  —  Personal  Assistant            ║
║                                                          ║
║        Next-Gen AI Desktop Assistant  v2.0              ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
"""


def check_api_key():
    """Validate API key presence."""
    key = os.getenv("OPENAI_API_KEY", "")
    if not key or key == "your_openai_api_key_here":
        print("\n⚠  API key not found. Please check your .env file.")
        print("   AI features will be limited. Local commands still work.\n")
        return False
    return True


def run_terminal_mode():
    """
    Terminal (CLI) mode for LEAFI.
    Simple REPL loop with all features except GUI.
    """
    from assistant import brain, commands, voice, memory, safety, utils

    print(BANNER)
    print("LEAFI online. All systems active. I am ready to assist you.")
    print("(Type 'exit' to quit, 'help' for commands)\n")

    voice.speak("LEAFI online. All systems active. I am ready to assist you.")

    pending_safety = None

    while True:
        try:
            user_input = input(f"  YOU ▸ ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nLEAFI ▸ Goodbye. Stay productive.")
            break

        if not user_input:
            continue

        t = user_input.lower()

        # Exit
        if t in ["exit", "quit", "bye", "goodbye"]:
            msg = "Goodbye. LEAFI shutting down. Stay productive."
            print(f"\nLEAFI ▸ {msg}\n")
            voice.speak(msg)
            import time; time.sleep(1.5)
            break

        # Help
        if t == "help":
            print("""
LEAFI ▸ Available Commands:
  open youtube / google / gmail / vscode / notepad / calculator
  open downloads / documents / desktop
  search google for <query>
  search youtube for <query>
  what time is it / what is today's date
  system status
  take screenshot
  create note <text>
  work mode
  remember my name is <name>
  what is my name
  shutdown pc / restart pc (with confirmation)
  exit / quit / bye
  (Any other input → AI answer)
""")
            continue

        # Safety confirmation pending
        if pending_safety:
            if t in ["yes", "y", "confirm"]:
                from assistant.commands import execute_safe_command
                response = execute_safe_command(pending_safety)
                pending_safety = None
            else:
                response = "Action cancelled. Standing by."
                pending_safety = None
            print(f"\nLEAFI ▸ {response}\n")
            voice.speak(utils.format_response(response))
            continue

        # Memory commands
        from assistant.memory import parse_remember_command, parse_recall_command
        if t.startswith("remember ") or "my name is" in t:
            response = parse_remember_command(user_input)
            print(f"\nLEAFI ▸ {response}\n")
            voice.speak(response)
            continue

        if any(x in t for x in ["what is my", "what did i", "my name", "my project", "last query"]):
            response = parse_recall_command(user_input)
            print(f"\nLEAFI ▸ {response}\n")
            voice.speak(response)
            continue

        # Safety check
        if safety.is_dangerous(user_input):
            msg = safety.get_confirmation_message(user_input)
            pending_safety = user_input
            print(f"\nLEAFI ▸ {msg}\n")
            continue

        # Local commands
        handled, response = commands.handle_command(user_input)
        if handled:
            if response.startswith("SAFETY_REQUIRED:"):
                cmd = response[16:]
                pending_safety = cmd
                msg = safety.get_confirmation_message(cmd)
                print(f"\nLEAFI ▸ {msg}\n")
                continue
            print(f"\nLEAFI ▸ {response}\n")
            voice.speak(utils.format_response(response))
            continue

        # AI fallback
        print("LEAFI ▸ Thinking...")
        response = brain.ask_ai(user_input)
        print(f"\nLEAFI ▸ {response}\n")
        voice.speak(utils.format_response(response))


def main():
    parser = argparse.ArgumentParser(description="LEAFI Personal AI Assistant")
    parser.add_argument("--cli", action="store_true", help="Run in terminal mode")
    args = parser.parse_args()

    check_api_key()

    if args.cli:
        run_terminal_mode()
    else:
        try:
            from assistant.gui import run_gui
            run_gui()
        except ImportError as e:
            print(f"\n⚠ GUI dependencies missing: {e}")
            print("  Run: pip install customtkinter")
            print("  Or use terminal mode: python main.py --cli\n")
            run_terminal_mode()
        except Exception as e:
            print(f"\n⚠ GUI failed to start: {e}")
            print("  Falling back to terminal mode...\n")
            run_terminal_mode()


if __name__ == "__main__":
    main()

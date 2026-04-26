"""
LEAFI Safety System
Confirms before executing dangerous or irreversible commands.
"""

DANGEROUS_KEYWORDS = [
    "shutdown", "shut down", "restart", "reboot",
    "delete files", "clear folder", "format", "rm -rf"
]


def is_dangerous(text: str) -> bool:
    """Check if a command is potentially dangerous."""
    t = text.lower()
    return any(kw in t for kw in DANGEROUS_KEYWORDS)


def get_confirmation_message(command: str) -> str:
    """Return a safety confirmation prompt."""
    return (
        f"⚠ This action may affect your system.\n"
        f"Command: '{command}'\n"
        f"Are you sure? Type YES to confirm, or NO to cancel."
    )

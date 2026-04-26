"""
LEAFI Commands System
Handles all local commands without needing AI/internet.
"""

import subprocess
import webbrowser
import os
import datetime
import pyautogui
import psutil
import platform

# ─── App paths (Windows) ───────────────────────────────────────────────
APP_MAP = {
    "notepad":     "notepad.exe",
    "calculator":  "calc.exe",
    "paint":       "mspaint.exe",
    "explorer":    "explorer.exe",
    "task manager":"taskmgr.exe",
    "cmd":         "cmd.exe",
    "powershell":  "powershell.exe",
    "settings":    "ms-settings:",
    "chrome":      r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "firefox":     r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "vscode":      r"C:\Users\%USERNAME%\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "spotify":     r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe",
    "discord":     r"C:\Users\%USERNAME%\AppData\Local\Discord\app-*\Discord.exe",
    "word":        "WINWORD.EXE",
    "excel":       "EXCEL.EXE",
    "powerpoint":  "POWERPNT.EXE",
}

WEBSITE_MAP = {
    "youtube":     "https://www.youtube.com",
    "google":      "https://www.google.com",
    "gmail":       "https://mail.google.com",
    "github":      "https://www.github.com",
    "chatgpt":     "https://chat.openai.com",
    "netflix":     "https://www.netflix.com",
    "twitter":     "https://www.twitter.com",
    "linkedin":    "https://www.linkedin.com",
    "reddit":      "https://www.reddit.com",
    "stackoverflow":"https://stackoverflow.com",
}

FOLDER_MAP = {
    "downloads":   os.path.expanduser("~/Downloads"),
    "documents":   os.path.expanduser("~/Documents"),
    "desktop":     os.path.expanduser("~/Desktop"),
    "pictures":    os.path.expanduser("~/Pictures"),
    "music":       os.path.expanduser("~/Music"),
    "videos":      os.path.expanduser("~/Videos"),
}


def handle_command(text: str) -> tuple[bool, str]:
    """
    Try to handle as a local command.
    Returns (handled: bool, response: str)
    """
    t = text.lower().strip()

    # ── Time & Date ──────────────────────────────────────
    if any(x in t for x in ["what time", "current time", "tell me the time"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        return True, f"The current time is {now}."

    if any(x in t for x in ["what date", "today's date", "what day", "today date"]):
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return True, f"Today is {today}."

    # ── System Status ────────────────────────────────────
    if any(x in t for x in ["system status", "system info", "cpu", "ram usage", "battery"]):
        return True, get_system_status()

    # ── Screenshot ───────────────────────────────────────
    if "screenshot" in t or "take screenshot" in t:
        return True, take_screenshot()

    # ── Open Website ─────────────────────────────────────
    if t.startswith("open "):
        target = t[5:].strip()
        if target in WEBSITE_MAP:
            webbrowser.open(WEBSITE_MAP[target])
            return True, f"Opening {target.capitalize()}."

        # Open folder
        if target in FOLDER_MAP:
            path = FOLDER_MAP[target]
            subprocess.Popen(f'explorer "{path}"')
            return True, f"Opening your {target.capitalize()} folder."

        # Open app
        if target in APP_MAP:
            return True, launch_app(target)

    # ── Search Commands ──────────────────────────────────
    if t.startswith("search google for ") or t.startswith("google "):
        query = t.replace("search google for ", "").replace("google ", "").strip()
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
        return True, f"Searching Google for '{query}'."

    if t.startswith("search youtube for ") or t.startswith("youtube "):
        query = t.replace("search youtube for ", "").replace("youtube ", "").strip()
        webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
        return True, f"Searching YouTube for '{query}'."

    # ── Create Note ──────────────────────────────────────
    if t.startswith("create note ") or t.startswith("note "):
        content = t.replace("create note ", "").replace("note ", "").strip()
        return True, create_note(content)

    # ── Work Mode ────────────────────────────────────────
    if "work mode" in t or "launch work mode" in t:
        return True, launch_work_mode()

    # ── Power Commands (with safety) ─────────────────────
    if any(x in t for x in ["shutdown", "shut down", "restart", "reboot"]):
        return True, "SAFETY_REQUIRED:" + t

    # ── Volume ───────────────────────────────────────────
    if "volume up" in t:
        pyautogui.press("volumeup")
        return True, "Volume increased."

    if "volume down" in t:
        pyautogui.press("volumedown")
        return True, "Volume decreased."

    if "mute" in t:
        pyautogui.press("volumemute")
        return True, "Audio muted."

    return False, ""


def launch_app(name: str) -> str:
    """Launch a Windows application."""
    path = APP_MAP.get(name, "")
    path = os.path.expandvars(path)
    try:
        if path.startswith("ms-"):
            os.startfile(path)
        elif os.path.exists(path):
            subprocess.Popen([path])
        else:
            subprocess.Popen(name)
        return f"Opening {name.capitalize()}."
    except Exception as e:
        return f"Could not open {name}. Error: {str(e)}"


def get_system_status() -> str:
    """Return CPU, RAM, and battery info."""
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        ram_used = round(ram.used / (1024 ** 3), 1)
        ram_total = round(ram.total / (1024 ** 3), 1)
        ram_pct = ram.percent

        status = f"CPU: {cpu}% | RAM: {ram_used}GB / {ram_total}GB ({ram_pct}%)"

        battery = psutil.sensors_battery()
        if battery:
            status += f" | Battery: {int(battery.percent)}%"
            if battery.power_plugged:
                status += " (Charging)"

        return status
    except Exception:
        return "System status unavailable."


def take_screenshot() -> str:
    """Take a screenshot and save it."""
    try:
        path = os.path.join(os.path.expanduser("~/Desktop"), f"LEAFI_screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        return f"Screenshot saved to Desktop."
    except Exception as e:
        return f"Screenshot failed: {str(e)}"


def create_note(content: str) -> str:
    """Create a quick text note."""
    try:
        path = os.path.expanduser("~/Documents/LEAFI_Notes")
        os.makedirs(path, exist_ok=True)
        filename = f"note_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(path, filename)
        with open(filepath, "w") as f:
            f.write(content)
        return f"Note created in your Documents folder."
    except Exception as e:
        return f"Could not create note: {str(e)}"


def launch_work_mode() -> str:
    """Open common work apps together."""
    webbrowser.open("https://mail.google.com")
    webbrowser.open("https://calendar.google.com")
    try:
        subprocess.Popen("notepad.exe")
    except Exception:
        pass
    return "Work mode activated. Opening mail, calendar, and notepad."


def execute_safe_command(text: str) -> str:
    """Execute dangerous command after user confirmed."""
    t = text.lower()
    try:
        if "shutdown" in t or "shut down" in t:
            subprocess.run(["shutdown", "/s", "/t", "10"])
            return "Shutting down in 10 seconds. Save your work."
        elif "restart" in t or "reboot" in t:
            subprocess.run(["shutdown", "/r", "/t", "10"])
            return "Restarting in 10 seconds."
    except Exception as e:
        return f"Command failed: {str(e)}"
    return "Command cancelled."

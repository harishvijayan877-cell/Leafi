"""
LEAFI GUI — Futuristic Desktop Interface
Dark theme with animated waveform, chat panel, live stats.
Uses CustomTkinter for modern look.
"""

import customtkinter as ctk
import tkinter as tk
import threading
import math
import time
import psutil
import datetime
import os
import sys

from assistant import voice, brain, commands, memory, safety, utils

# ─── Theme Setup ───────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# Color palette
C_BG       = "#080c10"   # Deep dark background
C_PANEL    = "#0d1117"   # Panel background
C_BORDER   = "#1a2332"   # Border color
C_GREEN    = "#00ff9d"   # LEAFI signature green
C_GREEN2   = "#00cc7a"   # Secondary green
C_CYAN     = "#00d4ff"   # Accent cyan
C_AMBER    = "#ffb300"   # Warning amber
C_TEXT     = "#e2e8f0"   # Main text
C_DIMTEXT  = "#4a6070"   # Dimmed text
C_USER_BG  = "#0f2027"   # User bubble
C_AI_BG    = "#0a1a0f"   # LEAFI bubble


class WaveformCanvas(tk.Canvas):
    """
    Animated audio waveform that pulses when LEAFI is speaking.
    Uses sine waves with randomized amplitude modulation.
    """

    def __init__(self, parent, width=500, height=80, **kwargs):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=C_BG,
            highlightthickness=0,
            **kwargs
        )
        self.w = width
        self.h = height
        self.phase = 0.0
        self.speaking = False
        self.idle_amp = 0.15      # Amplitude when idle (subtle breathing)
        self.speak_amp = 1.0     # Amplitude when speaking
        self.current_amp = 0.15
        self.target_amp = 0.15
        self.num_bars = 60
        self._running = True
        self._thread = threading.Thread(target=self._animate_loop, daemon=True)
        self._thread.start()

    def set_speaking(self, speaking: bool):
        """Toggle waveform animation state."""
        self.speaking = speaking
        self.target_amp = self.speak_amp if speaking else self.idle_amp

    def _animate_loop(self):
        """Background thread that updates waveform every 30ms."""
        import random
        bar_mods = [random.uniform(0.6, 1.0) for _ in range(self.num_bars)]

        while self._running:
            try:
                self.phase += 0.08 if self.speaking else 0.02

                # Smooth amplitude transition
                diff = self.target_amp - self.current_amp
                self.current_amp += diff * 0.12

                bar_w = self.w / self.num_bars
                half_h = self.h / 2

                self.delete("all")

                # Draw center line
                self.create_line(0, half_h, self.w, half_h,
                                  fill=C_BORDER, width=1)

                for i in range(self.num_bars):
                    x = i * bar_w + bar_w / 2

                    # Sine wave with multiple harmonics for organic feel
                    freq1 = 2.5
                    freq2 = 4.0
                    phase_off = (i / self.num_bars) * math.pi * 2

                    wave = (
                        math.sin(self.phase * freq1 + phase_off) * 0.6 +
                        math.sin(self.phase * freq2 + phase_off * 1.5) * 0.4
                    )
                    wave *= bar_mods[i]

                    amp = wave * self.current_amp * (half_h - 4)
                    amp = max(min(amp, half_h - 4), -(half_h - 4))

                    # Randomize bar mods slightly when speaking
                    if self.speaking and i % 3 == 0:
                        bar_mods[i] = random.uniform(0.5, 1.0)

                    # Color gradient: green center → cyan edges
                    ratio = abs(i / self.num_bars - 0.5) * 2
                    r1, g1, b1 = 0, 255, 157    # C_GREEN
                    r2, g2, b2 = 0, 212, 255    # C_CYAN
                    r = int(r1 + (r2 - r1) * ratio)
                    g = int(g1 + (g2 - g1) * ratio)
                    b = int(b1 + (b2 - b1) * ratio)

                    # Opacity based on amplitude
                    alpha = max(0.3, min(1.0, abs(amp) / (half_h - 4) + 0.3))
                    color = f"#{int(r*alpha):02x}{int(g*alpha):02x}{int(b*alpha):02x}"

                    y1 = half_h - abs(amp)
                    y2 = half_h + abs(amp)
                    bar_h = max(2, abs(amp) * 2)

                    if bar_h < 3:
                        # Draw dot for very small bars
                        self.create_oval(x-1, half_h-1, x+1, half_h+1,
                                          fill=C_BORDER, outline="")
                    else:
                        # Draw bar with rounded look (two rectangles + oval cap)
                        bw = max(2, bar_w * 0.55)
                        self.create_rectangle(
                            x - bw/2, y1, x + bw/2, y2,
                            fill=color, outline="", width=0
                        )

                # Glow effect: overlay semi-transparent center highlight
                if self.speaking or self.current_amp > 0.2:
                    self.create_rectangle(0, half_h-2, self.w, half_h+2,
                                           fill=C_BG, outline="", stipple="gray25")

                time.sleep(0.033)  # ~30fps
            except Exception:
                time.sleep(0.1)

    def stop(self):
        self._running = False


class LEAFIApp(ctk.CTk):
    """Main LEAFI Application Window."""

    def __init__(self):
        super().__init__()

        self.title("LEAFI — Personal AI Assistant")
        self.geometry("960x680")
        self.minsize(800, 580)
        self.configure(fg_color=C_BG)

        # Try to set icon
        try:
            self.iconbitmap("leafi.ico")
        except Exception:
            pass

        self._pending_safety = None   # Stores dangerous command awaiting confirm
        self._thinking = False

        self._build_ui()
        self._start_stats_updater()
        self._startup_sequence()

    # ─── UI Construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        """Build all UI components."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_main_area()
        self._build_input_bar()
        self._build_footer()

    def _build_header(self):
        """Top header bar with LEAFI title and status."""
        hdr = ctk.CTkFrame(self, fg_color=C_PANEL, height=58, corner_radius=0)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_columnconfigure(1, weight=1)
        hdr.grid_propagate(False)

        # Left: Logo area
        logo_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=18, pady=8, sticky="w")

        # Glowing orb indicator
        self.orb = tk.Canvas(logo_frame, width=16, height=16,
                               bg=C_PANEL, highlightthickness=0)
        self.orb.grid(row=0, column=0, padx=(0, 10))
        self._draw_orb(active=True)

        title = ctk.CTkLabel(
            logo_frame,
            text="L E A F I",
            font=ctk.CTkFont(family="Courier New", size=20, weight="bold"),
            text_color=C_GREEN
        )
        title.grid(row=0, column=1)

        subtitle = ctk.CTkLabel(
            logo_frame,
            text="Personal AI Assistant",
            font=ctk.CTkFont(size=10),
            text_color=C_DIMTEXT
        )
        subtitle.grid(row=1, column=1, sticky="w")

        # Right: Status chips
        status_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        status_frame.grid(row=0, column=2, padx=18, pady=8, sticky="e")

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="● ONLINE",
            font=ctk.CTkFont(family="Courier New", size=11),
            text_color=C_GREEN
        )
        self.status_label.grid(row=0, column=0, padx=8)

        self.time_label = ctk.CTkLabel(
            status_frame,
            text="",
            font=ctk.CTkFont(family="Courier New", size=11),
            text_color=C_DIMTEXT
        )
        self.time_label.grid(row=0, column=1, padx=8)

    def _draw_orb(self, active: bool = True):
        """Draw the glowing status orb."""
        self.orb.delete("all")
        color = C_GREEN if active else C_AMBER
        dim = "#1a3a2a" if active else "#3a2a0a"
        self.orb.create_oval(0, 0, 16, 16, fill=dim, outline="")
        self.orb.create_oval(3, 3, 13, 13, fill=color, outline="")

    def _build_main_area(self):
        """Middle section: waveform + chat panel + stats sidebar."""
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)
        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=0)
        main.grid_rowconfigure(1, weight=1)

        # ── Waveform Section ─────────────────────────────
        wave_frame = ctk.CTkFrame(main, fg_color=C_PANEL,
                                    corner_radius=10, height=100)
        wave_frame.grid(row=0, column=0, columnspan=2,
                         sticky="ew", pady=(0, 8))
        wave_frame.grid_propagate(False)
        wave_frame.grid_columnconfigure(0, weight=1)

        wave_label = ctk.CTkLabel(
            wave_frame,
            text="AUDIO WAVEFORM",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        )
        wave_label.grid(row=0, column=0, pady=(6, 0))

        self.waveform = WaveformCanvas(wave_frame, width=860, height=65)
        self.waveform.grid(row=1, column=0, padx=12, pady=(0, 8))

        # ── Chat Panel ───────────────────────────────────
        chat_frame = ctk.CTkFrame(main, fg_color=C_PANEL, corner_radius=10)
        chat_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        chat_frame.grid_rowconfigure(0, weight=0)
        chat_frame.grid_rowconfigure(1, weight=1)
        chat_frame.grid_columnconfigure(0, weight=1)

        chat_header = ctk.CTkLabel(
            chat_frame,
            text="CONVERSATION LOG",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        )
        chat_header.grid(row=0, column=0, padx=12, pady=(8, 4), sticky="w")

        self.chat_box = ctk.CTkTextbox(
            chat_frame,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=C_PANEL,
            text_color=C_TEXT,
            scrollbar_button_color=C_BORDER,
            scrollbar_button_hover_color=C_GREEN,
            corner_radius=0,
            wrap="word",
            state="disabled"
        )
        self.chat_box.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))

        # Tag colors for user vs LEAFI
        self.chat_box.tag_config("user_tag",   foreground=C_CYAN)
        self.chat_box.tag_config("leafi_tag",  foreground=C_GREEN)
        self.chat_box.tag_config("sys_tag",    foreground=C_AMBER)
        self.chat_box.tag_config("dim_tag",    foreground=C_DIMTEXT)

        # ── Stats Sidebar ────────────────────────────────
        sidebar = ctk.CTkFrame(main, fg_color=C_PANEL,
                                corner_radius=10, width=190)
        sidebar.grid(row=1, column=1, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="SYSTEM MONITOR",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        ).grid(row=0, column=0, padx=12, pady=(10, 6), sticky="w")

        # CPU
        self._stat_label(sidebar, "CPU", 1)
        self.cpu_bar = ctk.CTkProgressBar(sidebar, height=6,
                                            progress_color=C_GREEN,
                                            fg_color=C_BORDER)
        self.cpu_bar.grid(row=2, column=0, padx=12, pady=(0, 2), sticky="ew")
        self.cpu_val = self._stat_val(sidebar, "0%", 3)

        # RAM
        self._stat_label(sidebar, "RAM", 4)
        self.ram_bar = ctk.CTkProgressBar(sidebar, height=6,
                                            progress_color=C_CYAN,
                                            fg_color=C_BORDER)
        self.ram_bar.grid(row=5, column=0, padx=12, pady=(0, 2), sticky="ew")
        self.ram_val = self._stat_val(sidebar, "0GB", 6)

        # Battery
        self._stat_label(sidebar, "BATTERY", 7)
        self.bat_bar = ctk.CTkProgressBar(sidebar, height=6,
                                            progress_color=C_AMBER,
                                            fg_color=C_BORDER)
        self.bat_bar.grid(row=8, column=0, padx=12, pady=(0, 2), sticky="ew")
        self.bat_val = self._stat_val(sidebar, "N/A", 9)

        # Memory info
        ctk.CTkFrame(sidebar, fg_color=C_BORDER, height=1).grid(
            row=10, column=0, sticky="ew", padx=12, pady=8)

        self.mem_info = ctk.CTkLabel(
            sidebar,
            text="Memory\n—",
            font=ctk.CTkFont(family="Courier New", size=10),
            text_color=C_DIMTEXT,
            justify="left"
        )
        self.mem_info.grid(row=11, column=0, padx=12, sticky="w")

    def _stat_label(self, parent, text, row):
        ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        ).grid(row=row, column=0, padx=12, pady=(6, 0), sticky="w")

    def _stat_val(self, parent, text, row):
        lbl = ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(family="Courier New", size=11),
            text_color=C_TEXT
        )
        lbl.grid(row=row, column=0, padx=12, pady=(0, 4), sticky="w")
        return lbl

    def _build_input_bar(self):
        """Bottom input area with text field and send button."""
        bar = ctk.CTkFrame(self, fg_color=C_PANEL,
                            corner_radius=10, height=60)
        bar.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))
        bar.grid_columnconfigure(0, weight=1)
        bar.grid_propagate(False)

        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        inner.grid_columnconfigure(0, weight=1)

        self.input_field = ctk.CTkEntry(
            inner,
            placeholder_text="Type a command or ask anything...",
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color=C_BG,
            border_color=C_BORDER,
            border_width=1,
            text_color=C_TEXT,
            placeholder_text_color=C_DIMTEXT,
            height=38,
            corner_radius=6
        )
        self.input_field.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.input_field.bind("<Return>", self._on_enter)
        self.input_field.bind("<KeyRelease>", self._on_typing)

        self.send_btn = ctk.CTkButton(
            inner,
            text="SEND",
            font=ctk.CTkFont(family="Courier New", size=12, weight="bold"),
            fg_color=C_GREEN,
            hover_color=C_GREEN2,
            text_color=C_BG,
            width=80,
            height=38,
            corner_radius=6,
            command=self._on_send
        )
        self.send_btn.grid(row=0, column=1)

    def _build_footer(self):
        """Bottom status bar."""
        foot = ctk.CTkFrame(self, fg_color="transparent", height=24)
        foot.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 6))
        foot.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            foot,
            text="LEAFI v2.0 | Python AI Desktop Assistant",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        ).grid(row=0, column=0, sticky="w")

        self.thinking_label = ctk.CTkLabel(
            foot,
            text="",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_CYAN
        )
        self.thinking_label.grid(row=0, column=1)

        ctk.CTkLabel(
            foot,
            text="Press ENTER to send",
            font=ctk.CTkFont(family="Courier New", size=9),
            text_color=C_DIMTEXT
        ).grid(row=0, column=2, sticky="e")

    # ─── Chat Display ─────────────────────────────────────────────────────────

    def _add_message(self, sender: str, text: str, tag: str = "leafi_tag"):
        """Add a message to the chat box."""
        self.chat_box.configure(state="normal")

        ts = datetime.datetime.now().strftime("%H:%M")

        if sender == "YOU":
            self.chat_box.insert("end", f"\n[{ts}] ", "dim_tag")
            self.chat_box.insert("end", "YOU  ▸ ", "user_tag")
            self.chat_box.insert("end", f"{text}\n")
        elif sender == "SYS":
            self.chat_box.insert("end", f"\n  ── {text} ──\n", "sys_tag")
        else:
            self.chat_box.insert("end", f"[{ts}] ", "dim_tag")
            self.chat_box.insert("end", "LEAFI▸ ", "leafi_tag")
            self.chat_box.insert("end", f"{text}\n")

        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")

    def _set_thinking(self, thinking: bool):
        """Show/hide thinking indicator."""
        self._thinking = thinking
        if thinking:
            self.thinking_label.configure(text="⟳ Processing...")
            self.send_btn.configure(state="disabled", text="...")
            self._draw_orb(active=False)
        else:
            self.thinking_label.configure(text="")
            self.send_btn.configure(state="normal", text="SEND")
            self._draw_orb(active=True)

    # ─── Input Handling ───────────────────────────────────────────────────────

    def _on_enter(self, event=None):
        self._on_send()

    def _on_typing(self, event=None):
        pass  # Reserved for future live suggestions

    def _on_send(self):
        """Handle user input submission."""
        if self._thinking:
            return

        text = self.input_field.get().strip()
        if not text:
            return

        self.input_field.delete(0, "end")
        self._add_message("YOU", text)
        self._set_thinking(True)

        threading.Thread(target=self._process_input, args=(text,), daemon=True).start()

    def _process_input(self, text: str):
        """Process user input in background thread."""
        try:
            response = self._get_response(text)
            self.after(0, self._show_response, response)
        except Exception as e:
            self.after(0, self._show_response, f"Error: {str(e)[:80]}")

    def _get_response(self, text: str) -> str:
        """Route input to correct handler."""
        from assistant.memory import parse_remember_command, parse_recall_command

        t = text.lower().strip()

        # Exit commands
        if t in ["exit", "quit", "bye", "goodbye"]:
            self.after(500, self.destroy)
            return "Goodbye. LEAFI shutting down. Stay productive."

        # Safety confirmation pending
        if self._pending_safety:
            if t in ["yes", "y", "confirm"]:
                cmd = self._pending_safety
                self._pending_safety = None
                from assistant.commands import execute_safe_command
                return execute_safe_command(cmd)
            else:
                self._pending_safety = None
                return "Action cancelled. Standing by."

        # Memory: remember
        if t.startswith("remember ") or "my name is" in t:
            return parse_remember_command(text)

        # Memory: recall
        if any(x in t for x in ["what is my", "what did i", "my name", "my project", "last query", "previous"]):
            return parse_recall_command(text)

        # Safety check
        from assistant.safety import is_dangerous, get_confirmation_message
        if is_dangerous(text):
            self._pending_safety = text
            return get_confirmation_message(text)

        # Local commands
        handled, response = commands.handle_command(text)
        if handled:
            if response.startswith("SAFETY_REQUIRED:"):
                cmd = response[16:]
                self._pending_safety = cmd
                from assistant.safety import get_confirmation_message
                return get_confirmation_message(cmd)
            return response

        # Greeting shortcuts (fast, no API needed)
        greetings = {
            "hello": f"Hello! I'm LEAFI, your personal assistant. How can I help?",
            "hi": "Hi there. All systems ready. What do you need?",
            "good morning": "Good morning. All systems active. I'm ready to assist.",
            "good afternoon": "Good afternoon. How can I help you today?",
            "good evening": "Good evening. I'm online and ready.",
            "who are you": "I am LEAFI, your personal AI desktop assistant. How can I help you?",
            "what can you do": "I can open apps and websites, answer questions, remember things, take screenshots, check system stats, automate tasks, and much more.",
        }
        for greet, reply in greetings.items():
            if greet in t:
                return reply

        # AI fallback
        return brain.ask_ai(text)

    def _show_response(self, response: str):
        """Display LEAFI response and speak it."""
        self._set_thinking(False)
        self._add_message("LEAFI", response)

        # Speak the response
        clean = utils.format_response(response)
        voice.speak(
            clean,
            on_start=lambda: self.after(0, self.waveform.set_speaking, True),
            on_end=lambda: self.after(0, self.waveform.set_speaking, False)
        )

    # ─── Startup ──────────────────────────────────────────────────────────────

    def _startup_sequence(self):
        """Show startup message and greet user."""
        startup_msg = "LEAFI online. All systems active. I am ready to assist you."
        self._add_message("SYS", "SYSTEM BOOT")
        self.after(300, lambda: self._add_message("LEAFI", startup_msg))
        self.after(600, lambda: voice.speak(
            startup_msg,
            on_start=lambda: self.after(0, self.waveform.set_speaking, True),
            on_end=lambda: self.after(0, self.waveform.set_speaking, False)
        ))
        self.after(800, lambda: self._add_message(
            "SYS",
            f"User: {memory.get_user_name()} | Type 'help' to see commands"
        ))

    # ─── Stats Updater ────────────────────────────────────────────────────────

    def _start_stats_updater(self):
        """Start background thread for live system stats."""
        def update():
            while True:
                try:
                    cpu = psutil.cpu_percent(interval=1)
                    ram = psutil.virtual_memory()
                    ram_pct = ram.percent / 100
                    ram_gb = ram.used / (1024 ** 3)

                    bat = psutil.sensors_battery()
                    bat_pct = bat.percent / 100 if bat else 0

                    now = datetime.datetime.now().strftime("%H:%M:%S")

                    self.after(0, self._update_stats_ui,
                                cpu / 100, f"CPU {int(cpu)}%",
                                ram_pct, f"{ram_gb:.1f}GB",
                                bat_pct, f"{int(bat.percent)}%" if bat else "N/A",
                                now)
                except Exception:
                    time.sleep(2)

        threading.Thread(target=update, daemon=True).start()

    def _update_stats_ui(self, cpu, cpu_str, ram, ram_str, bat, bat_str, time_str):
        """Update stats UI on main thread."""
        try:
            self.cpu_bar.set(cpu)
            self.cpu_val.configure(text=cpu_str)
            self.ram_bar.set(ram)
            self.ram_val.configure(text=ram_str)
            self.bat_bar.set(bat)
            self.bat_val.configure(text=bat_str)
            self.time_label.configure(text=time_str)
        except Exception:
            pass

    def on_close(self):
        """Clean up on window close."""
        try:
            self.waveform.stop()
        except Exception:
            pass
        self.destroy()


def run_gui():
    """Launch the LEAFI GUI application."""
    app = LEAFIApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()

# LEAFI — Personal AI Desktop Assistant

```
╔══════════════════════════════════════════════════════════╗
║        L  E  A  F  I  —  Personal  Assistant            ║
║        Next-Gen AI Desktop Assistant  v2.0              ║
╚══════════════════════════════════════════════════════════╝
```

LEAFI — உங்களுக்கான personal AI assistant. JARVIS மாதிரி, ஆனா உங்களுக்கு மட்டுமே!

---

## 📁 Project Structure (Folder எப்படி இருக்கு)

```
LEAFI/
│── main.py              ← Entry point (இதை run பண்ணு)
│── requirements.txt     ← Dependencies list
│── .env                 ← API key வைக்கும் இடம்
│── README.md            ← இந்த file!
│── leafi_memory.json    ← Auto-create ஆகும் (memory store)
│
├── assistant/
│   ├── brain.py         ← OpenAI AI logic
│   ├── voice.py         ← Text-to-speech (பேசும்)
│   ├── commands.py      ← Local commands handler
│   ├── memory.py        ← User memory (JSON)
│   ├── safety.py        ← Dangerous command checker
│   ├── gui.py           ← Full GUI + Waveform
│   └── utils.py         ← Helper functions
```

---

## ⚙️ Install Steps (Install எப்படி பண்றது)

### Step 1: Python Install பண்ணு
Python 3.10+ வேணும். https://python.org இல் download பண்ணு.
Install பண்ணும்போது **"Add to PATH"** tick பண்ண மறக்காதே!

### Step 2: LEAFI Folder Create பண்ணு
```
எங்கே வேணும்னாலும் LEAFI folder வை. Example: C:\LEAFI
```

### Step 3: Files எல்லாம் copy பண்ணு
All files இந்த folder-ல போட்டுக்கோ.

### Step 4: Terminal திற (CMD or PowerShell)
```
LEAFI folder-க்கு போ:
cd C:\LEAFI
```

### Step 5: Dependencies install பண்ணு
```bash
pip install -r requirements.txt
```
இது கொஞ்சம் time எடுக்கும், wait பண்ணு 🕐

### Step 6: .env file setup பண்ணு
`.env` file திற, API key போடு:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```
API key இல்லாட்டாலும் local commands எல்லாம் work ஆகும்!

---

## 🚀 Run Steps (எப்படி start பண்றது)

### GUI Mode (Full Visual Interface):
```bash
python main.py
```

### Terminal Mode (Simple CLI):
```bash
python main.py --cli
```

---

## 🎤 Commands (என்ன சொல்லலாம்)

### Website Commands:
```
open youtube        → YouTube திறக்கும்
open google         → Google திறக்கும்
open gmail          → Gmail திறக்கும்
open github         → GitHub திறக்கும்
```

### App Commands:
```
open notepad        → Notepad திறக்கும்
open calculator     → Calculator திறக்கும்
open vscode         → VS Code திறக்கும்
open chrome         → Chrome திறக்கும்
```

### Folder Commands:
```
open downloads      → Downloads folder திறக்கும்
open documents      → Documents folder திறக்கும்
open desktop        → Desktop folder திறக்கும்
```

### Search Commands:
```
search google for machine learning
search youtube for tamil songs
```

### System Commands:
```
what time is it          → நேரம் சொல்லும்
what is today's date     → Date சொல்லும்
system status            → CPU, RAM, Battery info
take screenshot          → Screenshot எடுக்கும்
```

### Memory Commands:
```
remember my name is Harish     → Name save பண்ணும்
remember my project is LEAFI   → Project save பண்ணும்
what is my name                → Name சொல்லும்
what is my project             → Project சொல்லும்
what did I ask before          → Previous question சொல்லும்
```

### Automation Commands:
```
create note Meeting at 3pm     → Note create பண்ணும்
work mode                      → Work apps open பண்ணும்
volume up / volume down        → Volume control
```

### Safety Commands (Confirmation கேட்கும்):
```
shutdown pc    → "YES" type பண்ணா shutdown ஆகும்
restart pc     → "YES" type பண்ணா restart ஆகும்
```

### Exit:
```
exit / quit / bye / goodbye
```

---

## 🔧 Troubleshooting (Problem fix பண்றது)

### "pyttsx3 not working" problem:
```bash
pip install pyttsx3
pip install pywin32   (Windows-ல மட்டும்)
```

### "customtkinter not found":
```bash
pip install customtkinter
```

### "openai not found":
```bash
pip install openai
```

### "pyautogui error":
```bash
pip install pyautogui pillow
```

### API Key Error:
- `.env` file check பண்ணு
- Key-ல space இருக்கா பாரு — இருந்தா delete பண்ணு
- Key `sk-` இல் start ஆகணும்

### GUI திறக்கலை:
```bash
python main.py --cli
```
இது terminal mode-ல run ஆகும்.

---

## 🎨 Customize LEAFI Personality

`assistant/brain.py` file திற. இந்த section மாத்து:

```python
LEAFI_SYSTEM_PROMPT = """You are LEAFI...
```

உன்னோட personality add பண்ணலாம்:
- மொழி மாத்தலாம் (Tamil, English mix)
- Tone மாத்தலாம் (formal, casual, funny)
- Name மாத்தலாம்

### Voice Speed மாத்த:
`.env` file-ல:
```
LEAFI_VOICE_RATE=175    ← கூட்டினா fast, குறைச்சா slow
LEAFI_VOICE_VOLUME=1.0  ← 0.0 to 1.0
```

### Colors மாத்த:
`assistant/gui.py` file-ல top-ல color variables இருக்கு:
```python
C_GREEN = "#00ff9d"   ← இந்த color மாத்தலாம்
C_CYAN  = "#00d4ff"   ← Accent color
```

---

## 🔮 Future Upgrades (Coming Soon)

- 🎙️ Microphone voice input (Wake word: "Hey LEAFI")
- 📸 Screen reading & error detection
- 🗓️ Calendar & reminder integration
- 🌐 Weather & news updates
- 💻 Coding assistant mode
- 📱 Phone notification sync
- 🤖 Custom skill plugins

---

## 📞 Support

LEAFI project-ல problem-ஆ? README படி step-by-step follow பண்ணு.
Still problem-ஆ? `.env` file சரியா இருக்கா check பண்ணு first!

**LEAFI — உங்களுக்காக மட்டும். Always ready. Always loyal.** 🟢

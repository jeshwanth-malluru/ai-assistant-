# 🤖 ANU AI Assistant

### *Your Personal JARVIS — Powered by Python*

---

<div align="center">

**ANU** is a futuristic AI desktop assistant inspired by Iron Man's JARVIS.  
She features voice recognition, AI intelligence, system control,  
and a stunning **Iron Man–style dashboard** built with PyQt5.

`Voice Commands` · `AI Brain` · `System Control` · `Futuristic UI`

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎤 **Voice Recognition** | Continuous microphone listening with speech-to-text |
| 👂 **Wake Word** | Activate with "Hey Anu", "Hi Anu", or just "Anu" |
| 🗣️ **Female AI Voice** | Natural female voice responses via pyttsx3 |
| 🧠 **Dual AI Brain** | Switch between **OpenAI ChatGPT** (cloud) and **Ollama Llama3** (local) |
| 💻 **System Commands** | Open apps, search Wikipedia/Google, get time & system info |
| 🎨 **Iron Man UI** | Dark futuristic dashboard with animated radar, waveforms, and glowing elements |
| 📜 **Command History** | Real-time log of all interactions with timestamps |
| ⌨️ **Text Input** | Type commands directly in the dashboard |
| 🔧 **Error Recovery** | Graceful handling of mic errors, network issues, and AI failures |

---

## 📁 Project Structure

```
anu_ai_assistant/
│
├── main.py              # 🚀 Application entry point & controller
├── voice_engine.py      # 🎤 Speech recognition & text-to-speech
├── ai_brain.py          # 🧠 AI responses (OpenAI + Ollama)
├── system_commands.py   # 💻 System actions (open apps, search, etc.)
├── wake_word.py         # 👂 Wake word detection ("Hey Anu")
├── ui_dashboard.py      # 🎨 Iron Man–style PyQt5 dashboard
│
├── assets/              # 📂 Optional assets (icons, images)
├── requirements.txt     # 📦 Python dependencies
└── README.md            # 📖 This file
```

---

## 🛠️ Setup Instructions

### Prerequisites

- **Python 3.8+** (3.10+ recommended)
- **pip** (Python package manager)
- **Microphone** (for voice commands)
- **Speakers** (for voice responses)

### Step 1: Clone / Navigate to the Project

```bash
cd anu_ai_assistant
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

#### ⚠️ PyAudio Troubleshooting (Windows)

If `pip install PyAudio` fails, try one of these methods:

```bash
# Method 1: Using pipwin
pip install pipwin
pipwin install pyaudio

# Method 2: Download pre-built wheel from
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Then: pip install PyAudio‑0.2.14‑cp310‑cp310‑win_amd64.whl
```

### Step 4: Set Up AI Backend

#### Option A: Ollama (Local, Offline — Recommended for Beginners)

1. **Install Ollama:** Visit [ollama.com](https://ollama.com) and download the installer.

2. **Pull a model:**
   ```bash
   ollama pull llama3
   ```

3. **Start the Ollama server:**
   ```bash
   ollama serve
   ```
   > Ollama runs on `http://localhost:11434` by default.

#### Option B: OpenAI ChatGPT (Cloud, Online)

1. **Get an API key:** Visit [platform.openai.com](https://platform.openai.com) and create an API key.

2. **Install the library:**
   ```bash
   pip install openai
   ```

3. **Enter the key:** In ANU's dashboard, switch to "OpenAI" mode and enter your API key in the text field.

### Step 5: Run ANU

```bash
python main.py
```

🎉 **The Iron Man dashboard will appear!**

---

## 🎙️ Voice Commands

| Command | What ANU Does |
|---------|---------------|
| `Hey Anu` | Activates ANU (wake word) |
| `open chrome` | Opens Google Chrome |
| `open youtube` | Opens YouTube in browser |
| `open vs code` | Opens Visual Studio Code |
| `open calculator` | Opens the Calculator app |
| `open notepad` | Opens Notepad |
| `what is the time` | Tells the current time |
| `what is the date` | Tells today's date |
| `search wikipedia for Python` | Searches Wikipedia |
| `search google for AI news` | Opens a Google search |
| `system info` | Shows system information |
| `tell me a joke` | Tells a programming joke |
| `who are you` | ANU introduces herself |
| `what can you do` | Lists ANU's capabilities |
| `shutdown computer` | Schedules shutdown (60s delay) |
| `restart computer` | Schedules restart (60s delay) |
| `exit` / `quit` / `bye` | Closes ANU |

> **Tip:** If wake word is enabled, start every command with "Hey Anu".  
> Example: *"Hey Anu, open YouTube"*

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Send typed command |
| `Ctrl + M` | Toggle microphone |
| `Ctrl + Q` | Quit ANU |
| `Escape` | Minimize window |

---

## 🎨 UI Overview

ANU's dashboard features an **Iron Man JARVIS-inspired** design:

- **🔵 Animated Radar HUD** — Rotating sweep with glowing blips
- **📊 Audio Waveform** — Visualizes microphone activity
- **📜 Command Log** — Scrollable history with colored timestamps
- **🎛 Control Panel** — Toggle mic, wake word, switch AI modes
- **💬 Response Display** — ANU's latest response in glowing green
- **⏱️ Real-time Clock** — Displayed in the title bar

---

## ⚙️ Customization

### Change ANU's Voice Speed

In [voice_engine.py](voice_engine.py), modify the `rate` parameter in `SpeakWorker`:

```python
# Default: 160 words per minute
self.speak_worker = SpeakWorker(text, rate=160)

# Slower:
self.speak_worker = SpeakWorker(text, rate=130)

# Faster:
self.speak_worker = SpeakWorker(text, rate=190)
```

### Add Custom Apps

In [system_commands.py](system_commands.py), add entries to the `self.apps` dictionary:

```python
self.apps = {
    "chrome": "chrome",
    "my_app": "C:\\Path\\To\\MyApp.exe",  # Add your app here
    # ...
}
```

### Add Custom Websites

In [system_commands.py](system_commands.py), add entries to `self.websites`:

```python
self.websites = {
    "youtube": "https://www.youtube.com",
    "mysite":  "https://www.example.com",  # Add your site here
    # ...
}
```

### Change ANU's Personality

In [ai_brain.py](ai_brain.py), modify the `system_prompt`:

```python
self.system_prompt = (
    "You are ANU, a friendly and witty AI assistant..."
)
```

### Switch Ollama Model

```python
# In ai_brain.py, change the model:
self.ollama_model = "mistral"   # or "codellama", "phi3", etc.
```

### Change UI Colors

In [ui_dashboard.py](ui_dashboard.py), modify the `Colors` class:

```python
class Colors:
    CYAN = "#ff6600"    # Change accent to orange
    GREEN = "#ffaa00"   # Change response text to amber
    # ...
```

---

## 🔮 Future Upgrade Ideas

- [ ] **Emotion Detection** — Detect user mood from voice tone
- [ ] **Smart Home Integration** — Control IoT devices
- [ ] **Calendar Integration** — Schedule events and reminders
- [ ] **Email Reader** — Read and compose emails
- [ ] **Music Player** — Play/pause/skip music
- [ ] **Weather Updates** — Get real-time weather information
- [ ] **News Headlines** — Fetch latest news
- [ ] **Face Recognition** — Webcam-based user identification
- [ ] **Multi-language Support** — Speak in multiple languages
- [ ] **Plugin System** — Add features via plugins
- [ ] **Animated 3D Avatar** — 3D rendered ANU character
- [ ] **Voice Cloning** — Custom voice using AI TTS models
- [ ] **Persistent Memory** — Remember user preferences across sessions
- [ ] **Screen OCR** — Read text from screenshots
- [ ] **Code Assistant Mode** — Help write and debug code

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| **PyAudio won't install** | Use `pipwin install pyaudio` or download a `.whl` file |
| **"No microphone found"** | Check mic is connected and not muted in system settings |
| **Speech not recognized** | Speak clearly; check internet connection (Google API needs it) |
| **Ollama not responding** | Run `ollama serve` in a terminal first |
| **OpenAI errors** | Verify your API key is correct and has credits |
| **UI looks tiny on HiDPI** | The app enables high-DPI scaling automatically |
| **Voice sounds robotic** | pyttsx3 quality varies by OS; try adjusting the rate |
| **App crashes on startup** | Ensure all dependencies are installed: `pip install -r requirements.txt` |

---

## 📄 License

This project is open-source and available for personal and educational use.

---

<div align="center">

**Built with ❤️ and Python**

*"Hello. I am ANU, your personal AI assistant. How can I help you today?"*

</div>

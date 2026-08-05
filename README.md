# ✈️ AeroVoice — Aerospace Co-pilot Voice Assistant

A voice-activated AI co-pilot for aerospace communication built with Flask. Say a wake word and ask about flight status, weather, navigation, systems checks, or just crack an aviation joke — the co-pilot listens, responds, and speaks back using text-to-speech. Built as part of the **AICTE Shell Green AI Internship** under the **Aerospace (Data Analytics)** domain.

## ✨ Highlights

- 🎤 **Voice-activated** — hands-free operation using the Web Speech API; just say the wake word and speak your command
- 🗣️ **Text-to-speech responses** — the co-pilot speaks its reply back, just like a real first officer
- 🛩️ **Aviation intent detection** — understands flight status, weather, navigation, altitude, speed, fuel, systems check, and emergency commands
- ⚡ **Wake word activation** — choose from "AeroVoice", "Co-pilot", or "First Officer" as your activation phrase
- 🎛️ **Instrument panel** — live status display showing voice activation, voice profile, and system health
- 🎭 **Multiple voice profiles** — Standard, Deep Commander, British ATC, AI Assistant, Calm Controller
- 🌌 **Animated space UI** — starfield background with glowing cyan theme and responsive design

## 🛠️ Tech Stack

| Layer       | Technology                              |
|-------------|------------------------------------------|
| Backend     | Python 3 + Flask, Flask-CORS             |
| Frontend    | HTML5, CSS3, Vanilla JavaScript          |
| Voice I/O   | Web Speech API (SpeechRecognition + SpeechSynthesis) |
| UI          | Custom CSS with Orbitron + Exo 2 fonts   |
| State       | LocalStorage (wake word persistence)     |

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- A modern browser with Web Speech API support (Chrome or Edge recommended)
- pip

### Setup

```bash
# 1. Navigate to the project folder
cd "Aero Voice"

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install flask flask-cors
```

### Run

```bash
# Activate virtual environment (if not already active)
venv\Scripts\activate        # Windows

# Start the server
python backend/app.py
```

Open **http://localhost:8080** in your browser (Chrome or Edge for voice support).

## 📖 How It Works

1. The user opens the app and clicks **ENGAGE VOICE COMM** to start listening.
2. The browser's SpeechRecognition API captures continuous audio input.
3. When the user says a wake word ("AeroVoice", "Co-pilot", or "First Officer"), the co-pilot activates.
4. The spoken command is sent to the Flask backend via `POST /chat`.
5. The backend detects the intent (flight status, weather, navigation, etc.) using keyword matching.
6. A context-appropriate response is randomly selected and returned as JSON.
7. The frontend displays the response and uses SpeechSynthesis to speak it aloud.
8. The instrument panel updates to reflect the current system state.

## 📁 Project Structure

```
Aero Voice/
├── backend/
│   └── app.py              # Flask server, intent detection, response engine
├── frontend/
│   ├── index.html           # UI with animated space theme
│   ├── script.js            # Voice recognition, TTS, and UI logic
│   └── styles.css           # Responsive CSS with space aesthetic
└── README.md
```

## 📸 Usage

1. Open http://localhost:8080 in **Chrome** or **Edge**
2. Click **ENGAGE VOICE COMM** to start the microphone
3. Say **"AeroVoice"** followed by a command, for example:
   - "AeroVoice, what's the flight status?"
   - "AeroVoice, weather update"
   - "AeroVoice, systems check"
   - "AeroVoice, tell me a joke"
4. The co-pilot responds verbally and displays the text on screen
5. You can also click the **quick command buttons** at the bottom for instant actions

## 🎯 Supported Intents

| Intent | Trigger Keywords | Example |
|--------|-----------------|---------|
| Greeting | hello, hi, hey, greetings | "Hello co-pilot" |
| Flight Status | flight, status, track, radar | "Check flight status" |
| Weather | weather, wind, temperature, visibility | "Weather update" |
| Navigation | navigate, direction, course, heading | "Navigation assist" |
| Altitude | altitude, height, feet, flight level | "Current altitude?" |
| Speed | speed, velocity, knots, mach | "What's our speed?" |
| Fuel | fuel, tank, gas, consumption | "Fuel levels?" |
| Systems Check | system, check, diagnostic, engine | "Systems check" |
| Emergency | emergency, help, problem, mayday | "Emergency!" |
| Joke | joke, funny, humor | "Tell me a joke" |
| Thanks | thank, thanks, appreciate | "Thanks!" |

## ⚠️ Notes

- **Browser support**: Voice features require Chrome or Edge. Firefox and Safari have limited Web Speech API support.
- No external API keys required — all intent detection runs locally on the backend.
- The wake word can be changed from the dropdown in the UI (AeroVoice, Co-pilot, or First Officer).

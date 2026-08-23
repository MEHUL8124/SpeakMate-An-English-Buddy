# 🎙️ SpeakMate 2.0 - Real-Time AI Voice Assistant

> A production-ready, low-latency AI voice assistant featuring a **3D Volumetric Three.js Particle Sphere**, real-time **Web Audio API visualizers**, streaming speech recognition, and instant neural text-to-speech output.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Experience_SpeakMate-8B5CF6?style=for-the-badge&logo=render)](https://speakmate-ai.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Three.js](https://img.shields.io/badge/Three.js-WebGL-000000?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org)

---

## ✨ Features

- **HERO 3D Volumetric AI Sphere**: Rendered in Three.js/WebGL with 4,500+ GPU particles, sine wave energy streams, and real-time audio-reactivity (bass pulsation, mid-frequency surface waves, treble spark flares).
- **Sub-Second Streaming Audio Pipeline**:
  - **Streaming STT**: Browser Web Speech API & SpeechRecognition fallback.
  - **Streaming LLM**: Asynchronous token streaming powered by Gemini API.
  - **Streaming TTS**: Neural voice audio synthesis using `edge-tts` (8 high-definition voice packages across US, UK, Australian, Indian, Canadian, and Irish accents).
- **Instant Barge-In Interruption**: Speak or press `ESC` to immediately interrupt the AI and start a new request.
- **Glassmorphic UI & History Drawer**: Futuristic OLED dark interface with real-time status indicators, live transcription timeline, developer metrics, and saved conversation sessions.

---

## 🚀 Quick Start (Local Setup)

### Prerequisites
- Python 3.10 or higher
- A free **Gemini API Key** from [Google AI Studio](https://aistudio.google.com)

### 1. Clone Repository & Setup Environment
```bash
git clone https://github.com/YOUR_USERNAME/speakmate.git
cd speakmate

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 3. Run Application
```bash
python -m uvicorn backend.main:app --reload --port 8000
```
Open **`http://localhost:8000`** in your browser!

---

## 🌐 How to Host Live (Free Web Server Link)

Since SpeakMate uses **WebSockets** and a **Python FastAPI backend**, it requires a hosting service with WebSocket support (rather than static GitHub Pages).

### Deploying for FREE on [Render.com](https://render.com) (Recommended)

1. Push your repository to GitHub.
2. Sign up on [Render.com](https://render.com) (Free account).
3. Click **New +** ➔ Select **Web Service**.
4. Connect your GitHub repository `speakmate`.
5. Select **Docker** as the Environment.
6. In **Environment Variables**, add:
   - Key: `GEMINI_API_KEY`
   - Value: `your_gemini_api_key`
7. Click **Create Web Service**.

Render will build the Docker container and give you a **live URL** (e.g. `https://speakmate-ai.onrender.com`). Anyone can click this link in your GitHub README to test SpeakMate live!

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

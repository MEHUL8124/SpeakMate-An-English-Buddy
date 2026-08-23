import base64
import hashlib
import logging
import streamlit as st
import streamlit.components.v1 as components

from utils.config import Config
from services.speech_to_text import transcribe_audio
from services.conversation import generate_ai_response
from services.text_to_speech import text_to_speech

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Streamlit Page Configuration
st.set_page_config(
    page_title="SpeakMate 🎙️ Real-Time Voice Partner",
    page_icon="🎙️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom Styling (Minimal, modern design with sidebar controls)
CUSTOM_CSS = """
<style>
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    .header-container {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .header-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .header-subtitle {
        font-size: 1.1rem;
        color: #6B7280;
        font-weight: 400;
    }
    
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.45rem 1.2rem;
        border-radius: 9999px;
        font-size: 0.92rem;
        font-weight: 600;
        margin: 0.6rem 0 1rem 0;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }
    .status-ready {
        background-color: #ECFDF5;
        color: #059669;
        border: 1px solid #A7F3D0;
    }
    .status-listening {
        background-color: #FEF3C7;
        color: #D97706;
        border: 1px solid #FDE68A;
        animation: pulse 1.2s infinite;
    }
    .status-thinking {
        background-color: #EEF2FF;
        color: #4F46E5;
        border: 1px solid #C7D2FE;
        animation: pulse 1s infinite;
    }
    .status-speaking {
        background-color: #F0FDF4;
        color: #16A34A;
        border: 1px solid #BBF7D0;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.75; transform: scale(0.98); }
    }

    .stChatMessage {
        border-radius: 16px !important;
        padding: 1rem !important;
        margin-bottom: 0.75rem !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Session States
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi there! I'm SpeakMate. Ready for a real-time English chat?"
        }
    ]

if "status" not in st.session_state:
    st.session_state.status = "Ready"

if "processed_audio_hashes" not in st.session_state:
    st.session_state.processed_audio_hashes = set()

if "latest_audio_response" not in st.session_state:
    st.session_state.latest_audio_response = None


# Sidebar Voice Controls
with st.sidebar:
    st.markdown("### 🎛️ Voice & Speed Settings")
    st.markdown("Customize SpeakMate's voice speed and accent for real-time practice.")
    
    # Assistant Voice Speed Slider
    voice_speed = st.slider(
        "⚡ Assistant Speech Speed",
        min_value=0.50,
        max_value=2.00,
        value=1.15,
        step=0.05,
        help="Adjust how fast SpeakMate speaks (0.50x slow to 2.00x fast)."
    )
    
    # Assistant Accent Selection
    voice_accent = st.selectbox(
        "🎙️ Voice Accent",
        ["US English (US)", "UK English (UK)", "Australian (AU)", "Indian (IN)", "Canadian (CA)"],
        index=0
    )
    
    st.markdown("---")
    if st.button("🔄 Reset Chat", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hi there! I'm SpeakMate. Ready for a real-time English chat?"
            }
        ]
        st.session_state.processed_audio_hashes = set()
        st.session_state.latest_audio_response = None
        st.session_state.status = "Ready"
        st.rerun()


def set_status(status_text: str):
    """Updates status indicator."""
    st.session_state.status = status_text


def autoplay_audio(audio_bytes: bytes, speed: float = 1.15):
    """Renders HTML5 audio player via components.html to reliably set playbackRate and autoplay."""
    b64 = base64.b64encode(audio_bytes).decode("utf-8")
    components.html(
        f"""
        <div style="font-family: sans-serif; display: flex; align-items: center; gap: 8px;">
            <audio id="audio_player" controls autoplay style="width: 100%; height: 42px; border-radius: 8px;">
                <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
        </div>
        <script>
            var player = document.getElementById("audio_player");
            if (player) {{
                player.playbackRate = {speed};
                player.play().catch(function(err) {{
                    console.log("Autoplay notice:", err);
                }});
            }}
        </script>
        """,
        height=50
    )


# Render Header
st.markdown(
    """
    <div class="header-container">
        <div class="header-title">SpeakMate 🎙️</div>
        <div class="header-subtitle">Real-Time AI English Conversation Assistant</div>
    </div>
    """,
    unsafe_allow_html=True
)

# Key Validation Banner
is_keys_valid, key_warning = Config.validate_keys()
if not is_keys_valid:
    st.warning(
        f"{key_warning}\n\n"
        "👉 Add your API key in the `.env` file: `GEMINI_API_KEY=your_key`"
    )

# Render Live Status Indicator
status_class_map = {
    "Ready": ("status-ready", f"🟢 Ready - Voice Speed: {voice_speed:.2f}x"),
    "Listening...": ("status-listening", "🎙️ Listening to your voice..."),
    "Thinking...": ("status-thinking", "🧠 Thinking fast..."),
    "Speaking...": ("status-speaking", f"🔊 Speaking at {voice_speed:.2f}x..."),
}

status_css, status_label = status_class_map.get(
    st.session_state.status, ("status-ready", f"🟢 {st.session_state.status}")
)

st.markdown(
    f"""
    <div style="text-align: center;">
        <span class="status-badge {status_css}">
            {status_label}
        </span>
    </div>
    """,
    unsafe_allow_html=True
)

# Render Conversation History
chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        role = message["role"]
        avatar = "👤" if role == "user" else "🎙️"
        with st.chat_message(role, avatar=avatar):
            st.write(message["content"])

# Trigger instant audio playback for AI response
if st.session_state.latest_audio_response:
    autoplay_audio(st.session_state.latest_audio_response, speed=voice_speed)
    st.session_state.latest_audio_response = None


# Input Handler
def handle_user_input(user_text: str):
    """Handles text or transcribed speech input with low-latency execution."""
    if not user_text.strip():
        return

    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_text})
    set_status("Thinking...")

    try:
        # Generate low-latency AI response
        ai_reply = generate_ai_response(st.session_state.messages)
        st.session_state.messages.append({"role": "assistant", "content": ai_reply})

        set_status("Speaking...")

        # Synthesize audio with selected accent
        try:
            audio_bytes = text_to_speech(ai_reply, accent_label=voice_accent)
            st.session_state.latest_audio_response = audio_bytes
        except Exception as tts_err:
            logger.error(f"TTS Error: {tts_err}")

    except Exception as e:
        logger.error(f"Conversation error: {e}")
        st.error(f"Error: {str(e)}")

    finally:
        set_status("Ready")
        st.rerun()


# Voice Controls
st.markdown("<hr style='margin: 1.2rem 0 0.8rem 0; border: none; border-top: 1px solid #E5E7EB;'>", unsafe_allow_html=True)

st.markdown("##### 🎙️ Voice Input")

if hasattr(st, "audio_input"):
    recorded_audio = st.audio_input("Press microphone to speak", key="mic_input_fast")
else:
    try:
        from audio_recorder_streamlit import audio_recorder
        recorded_audio = audio_recorder(text="Click to speak", icon_name="microphone", icon_size="2x")
    except ImportError:
        recorded_audio = st.file_uploader("Upload audio file", type=["wav", "mp3", "webm", "m4a"])

if recorded_audio:
    if hasattr(recorded_audio, "read"):
        audio_bytes = recorded_audio.read()
    elif isinstance(recorded_audio, bytes):
        audio_bytes = recorded_audio
    else:
        audio_bytes = b""

    if audio_bytes:
        audio_hash = hashlib.md5(audio_bytes).hexdigest()

        if audio_hash not in st.session_state.processed_audio_hashes:
            st.session_state.processed_audio_hashes.add(audio_hash)
            set_status("Listening...")

            with st.spinner("Recognizing..."):
                try:
                    mime = getattr(recorded_audio, "type", "audio/wav")
                    transcribed_text = transcribe_audio(audio_bytes, mime_type=mime)
                    
                    if transcribed_text and transcribed_text.strip():
                        handle_user_input(transcribed_text)
                    else:
                        st.warning("Could not hear clearly. Please try speaking again!")
                        set_status("Ready")
                except Exception as stt_err:
                    logger.error(f"STT Error: {stt_err}")
                    st.error(f"Speech error: {str(stt_err)}")
                    set_status("Ready")

# Text Fallback Option
with st.expander("💬 Prefer typing? Click to open text chat"):
    with st.form(key="fast_text_form", clear_on_submit=True):
        user_typed_text = st.text_input("Type message...", placeholder="e.g. How are you doing?")
        submit_button = st.form_submit_button("Send 🚀")
        if submit_button and user_typed_text:
            handle_user_input(user_typed_text)

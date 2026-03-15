"""
╔══════════════════════════════════════════════════════════════╗
║               ANU AI ASSISTANT — Voice Engine                ║
║                                                              ║
║   Handles all voice I/O:                                     ║
║     • Continuous microphone listening (background thread)    ║
║     • Speech-to-text via Google Speech Recognition           ║
║     • Text-to-speech with female voice (pyttsx3)             ║
╚══════════════════════════════════════════════════════════════╝
"""

import time
from PyQt5.QtCore import QThread, pyqtSignal


# ═════════════════════════════════════════════════════════════
#  VOICE LISTENER — Background Thread for Speech Recognition
# ═════════════════════════════════════════════════════════════

class VoiceListener(QThread):
    """
    Runs in a background thread, continuously listens to the
    microphone, converts speech to text, and emits signals.

    Signals:
        text_recognized(str)  — Emitted when speech is converted to text
        status_changed(str)   — Emitted when listener status changes
        listening_state(bool) — True while actively listening
        error_occurred(str)   — Emitted on errors (mic issues, etc.)
    """

    # ── Qt Signals (thread-safe communication with UI) ──────
    text_recognized = pyqtSignal(str)
    status_changed = pyqtSignal(str)
    listening_state = pyqtSignal(bool)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.is_running = True

        # ── Import speech_recognition here for clean error messages ──
        try:
            import speech_recognition as sr
            self.sr = sr
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8
            self._mic_available = True
        except ImportError:
            self._mic_available = False
            print("[ANU] SpeechRecognition not installed. Run: pip install SpeechRecognition")
        except Exception as e:
            self._mic_available = False
            print(f"[ANU] Microphone init error: {e}")

    def run(self):
        """Main listening loop — runs in background thread."""
        if not self._mic_available:
            self.error_occurred.emit(
                "Speech recognition unavailable. Install SpeechRecognition and PyAudio."
            )
            return

        # ── Calibrate for ambient noise on startup ──────────
        try:
            with self.sr.Microphone() as source:
                self.status_changed.emit("Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
                self.status_changed.emit("Microphone calibrated")
        except Exception as e:
            self.error_occurred.emit(f"Microphone not found: {e}")
            return

        # ── Continuous Listening Loop ───────────────────────
        while self.is_running:
            try:
                with self.sr.Microphone() as source:
                    self.listening_state.emit(True)
                    self.status_changed.emit("Listening...")

                    # Listen with timeout to avoid infinite blocking
                    audio = self.recognizer.listen(
                        source,
                        timeout=8,
                        phrase_time_limit=12
                    )

                self.listening_state.emit(False)
                self.status_changed.emit("Processing speech...")

                # ── Convert Speech → Text (using Google API) ──
                text = self.recognizer.recognize_google(audio).lower().strip()

                if text:
                    self.text_recognized.emit(text)
                    self.status_changed.emit("Ready")

            except self.sr.WaitTimeoutError:
                # No speech detected within timeout — just keep listening
                self.status_changed.emit("Listening...")
                continue

            except self.sr.UnknownValueError:
                # Speech was detected but couldn't be understood
                self.status_changed.emit("Listening...")
                continue

            except self.sr.RequestError as e:
                # Google Speech API error (network issue)
                self.error_occurred.emit(f"Speech service error: {e}")
                self.status_changed.emit("Reconnecting...")
                time.sleep(3)

            except OSError as e:
                # Microphone hardware error
                self.error_occurred.emit(f"Microphone error: {e}")
                self.status_changed.emit("Mic error — retrying...")
                time.sleep(3)

            except Exception as e:
                # Catch-all for unexpected errors
                self.error_occurred.emit(f"Voice error: {e}")
                time.sleep(2)

    def stop(self):
        """Gracefully stop the listening loop."""
        self.is_running = False
        self.listening_state.emit(False)
        self.status_changed.emit("Microphone stopped")


# ═════════════════════════════════════════════════════════════
#  SPEAK WORKER — Background Thread for Text-to-Speech
# ═════════════════════════════════════════════════════════════

class SpeakWorker(QThread):
    """
    Runs TTS in a background thread so the UI stays responsive.

    Creates its OWN pyttsx3 engine instance inside run() to avoid
    cross-thread issues (pyttsx3 is not thread-safe).

    Voice Settings:
        • Female voice (Windows: Zira, or first available female)
        • Speaking rate: 160 words per minute (natural pace)
        • Volume: 90%
    """

    def __init__(self, text, rate=160, volume=0.9):
        super().__init__()
        self.text = text
        self.rate = rate
        self.volume = volume

    def run(self):
        """Speak the text (runs in its own thread)."""
        try:
            import pyttsx3

            # Create a fresh engine in THIS thread
            engine = pyttsx3.init()

            # ── Select Female Voice ─────────────────────────
            voices = engine.getProperty('voices')
            female_voice_set = False

            for voice in voices:
                name_lower = voice.name.lower()
                # Windows: "Microsoft Zira" is female
                # Linux/Mac: look for "female" in name
                if any(kw in name_lower for kw in ['zira', 'female', 'hazel', 'susan']):
                    engine.setProperty('voice', voice.id)
                    female_voice_set = True
                    break

            # Fallback: use second voice (often female on Windows)
            if not female_voice_set and len(voices) > 1:
                engine.setProperty('voice', voices[1].id)

            # ── Configure Speech Properties ─────────────────
            engine.setProperty('rate', self.rate)
            engine.setProperty('volume', self.volume)

            # ── Speak! ──────────────────────────────────────
            engine.say(self.text)
            engine.runAndWait()
            engine.stop()

        except ImportError:
            print("[ANU] pyttsx3 not installed. Run: pip install pyttsx3")
        except Exception as e:
            print(f"[ANU] TTS Error: {e}")

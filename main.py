"""
╔══════════════════════════════════════════════════════════════╗
║               ANU AI ASSISTANT — Main Entry Point            ║
║                                                              ║
║   ANU is a futuristic AI assistant inspired by JARVIS.       ║
║   She features voice recognition, AI intelligence,           ║
║   system control, and an Iron Man–style dashboard UI.        ║
║                                                              ║
║   Run this file to start ANU:                                ║
║       python main.py                                         ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

# ── Import ANU Modules ──────────────────────────────────────
from ui_dashboard import ANUDashboard
from voice_engine import VoiceListener, SpeakWorker
from ai_brain import AIBrain
from system_commands import SystemCommands
from wake_word import WakeWordDetector


class ANUAssistant:
    """
    Main controller class — the brain that connects all ANU components:
      • Voice Engine  (listening + speaking)
      • AI Brain      (intelligence via Google Gemini or Ollama)
      • System Cmds   (open apps, search, etc.)
      • Wake Word     ("Hey Anu" activation)
      • Dashboard UI  (Iron Man–style interface)
    """

    def __init__(self):
        # ── Initialize Core Components ──────────────────────
        self.ai_brain = AIBrain(mode="gemini")
        self.system_commands = SystemCommands()
        self.wake_word = WakeWordDetector()

        # ── Voice State Tracking ────────────────────────────
        self.is_listening = False
        self.is_speaking = False
        self.wake_word_active = False  # Wake word OFF by default for ease of use

        # ── Create the Futuristic Dashboard UI ──────────────
        self.dashboard = ANUDashboard()
        self.dashboard.set_status("Initializing ANU...")

        # ── Connect UI Signals to Controller Slots ──────────
        self.dashboard.text_command_sent.connect(self.process_text_command)
        self.dashboard.mode_changed.connect(self.change_ai_mode)
        self.dashboard.mic_toggled.connect(self.toggle_microphone)
        self.dashboard.wake_word_toggled.connect(self.toggle_wake_word)

        # ── Initialize Voice Listener (background thread) ───
        self.voice_listener = None
        self.speak_worker = None
        self._init_voice_listener()

        # ── Delayed Startup Greeting ────────────────────────
        QTimer.singleShot(1500, self.startup_greeting)

    # ─────────────────────────────────────────────────────────
    #  INITIALIZATION
    # ─────────────────────────────────────────────────────────

    def _init_voice_listener(self):
        """Create the voice listener thread (does NOT start it yet)."""
        try:
            self.voice_listener = VoiceListener()
            self.voice_listener.text_recognized.connect(self.on_speech_recognized)
            self.voice_listener.status_changed.connect(self.dashboard.set_status)
            self.voice_listener.listening_state.connect(self.on_listening_state_changed)
            self.voice_listener.error_occurred.connect(self.on_voice_error)
            self.dashboard.set_status("Voice engine ready")
        except Exception as e:
            self.dashboard.set_status(f"Voice init failed: {e}")
            self.dashboard.add_to_history("SYSTEM", f"Voice initialization failed: {e}")

    def startup_greeting(self):
        """Play the startup greeting when ANU comes online."""
        greeting = "Hello. I am ANU, your personal AI assistant. How can I help you today?"
        self.dashboard.set_status("ANU Online")
        self.dashboard.set_response(greeting)
        self.dashboard.add_to_history("ANU", greeting)
        self.dashboard.set_radar_status("READY")
        self.speak(greeting)

        # ── Auto-start microphone so voice works immediately ──
        QTimer.singleShot(2500, self._auto_start_mic)

    def _auto_start_mic(self):
        """Automatically enable the microphone on startup."""
        self.dashboard.mic_btn.setChecked(True)
        self.dashboard._on_mic_toggled()
        self.toggle_microphone(True)

    # ─────────────────────────────────────────────────────────
    #  TOGGLE CONTROLS
    # ─────────────────────────────────────────────────────────

    def toggle_microphone(self, enabled):
        """Start or stop the voice listener thread."""
        if enabled:
            # Recreate the listener each time (QThread can't restart after finishing)
            if self.voice_listener and self.voice_listener.isRunning():
                self.voice_listener.stop()
                self.voice_listener.wait(3000)
            self._init_voice_listener()
            if self.voice_listener:
                self.voice_listener.is_running = True
                self.voice_listener.start()
                self.is_listening = True
                self.dashboard.set_status("Listening...")
                self.dashboard.add_to_history("SYSTEM", "Microphone activated")
        else:
            if self.voice_listener and self.voice_listener.isRunning():
                self.voice_listener.stop()
                self.voice_listener.wait(3000)
            self.is_listening = False
            self.dashboard.set_listening(False)
            self.dashboard.set_status("Microphone off")
            self.dashboard.add_to_history("SYSTEM", "Microphone deactivated")

    def toggle_wake_word(self, enabled):
        """Enable or disable the wake word requirement."""
        self.wake_word_active = enabled
        state = "enabled" if enabled else "disabled"
        self.dashboard.add_to_history("SYSTEM", f"Wake word {state}")

    def change_ai_mode(self, mode):
        """Switch between AI backends: 'gemini' or 'ollama'."""
        self.ai_brain.set_mode(mode)
        # If switching to Gemini and user entered a custom key, apply it
        if mode == "gemini":
            api_key = self.dashboard.api_key_input.text().strip()
            if api_key:
                self.ai_brain.set_gemini_key(api_key)
        self.dashboard.add_to_history("SYSTEM", f"AI mode switched to {mode.upper()}")
        self.dashboard.set_status(f"AI Mode: {mode.upper()}")

    # ─────────────────────────────────────────────────────────
    #  SPEECH EVENT HANDLERS
    # ─────────────────────────────────────────────────────────

    def on_speech_recognized(self, text):
        """Called when the voice listener recognizes speech."""
        if not text.strip():
            return

        self.dashboard.add_to_history("YOU", text)

        # ── Check Wake Word (if required) ───────────────────
        if self.wake_word_active:
            detected, command = self.wake_word.check(text)
            if not detected:
                return  # Ignore — wake word not spoken
            if not command:
                # Wake word only, no command yet
                response = "Yes? I'm listening."
                self.dashboard.set_response(response)
                self.dashboard.add_to_history("ANU", response)
                self.speak(response)
                return
            text = command

        self.process_command(text)

    def on_listening_state_changed(self, is_listening):
        """Update UI animations when listening state changes."""
        self.dashboard.set_listening(is_listening)

    def on_voice_error(self, error_msg):
        """Handle voice engine errors gracefully."""
        self.dashboard.add_to_history("ERROR", error_msg)
        self.dashboard.set_status("Voice error — retrying...")

    # ─────────────────────────────────────────────────────────
    #  COMMAND PROCESSING PIPELINE
    # ─────────────────────────────────────────────────────────

    def process_text_command(self, text):
        """Handle text input from the dashboard's text field."""
        if not text.strip():
            return
        self.dashboard.add_to_history("YOU", text)
        self.process_command(text)

    def process_command(self, command):
        """
        Main processing pipeline:
          1. Try as a system command (open app, time, search, etc.)
          2. If not a system command → send to AI brain
        """
        self.dashboard.set_status("Processing...")
        self.dashboard.set_radar_status("PROCESSING")

        # ── Step 1: Try System Command ──────────────────────
        result = self.system_commands.execute(command)

        if result == "EXIT_PROGRAM":
            response = "Goodbye. Shutting down ANU systems."
            self.dashboard.set_response(response)
            self.dashboard.add_to_history("ANU", response)
            self.speak(response)
            QTimer.singleShot(3000, QApplication.quit)
            return

        if result:
            self.dashboard.set_response(result)
            self.dashboard.add_to_history("ANU", result)
            self.speak(result)
        else:
            # ── Step 2: AI Brain (general intelligence) ─────
            self.dashboard.set_status("Thinking...")
            response = self.ai_brain.get_response(command)
            self.dashboard.set_response(response)
            self.dashboard.add_to_history("ANU", response)
            self.speak(response)

        self.dashboard.set_status("Ready")
        self.dashboard.set_radar_status("READY")

    # ─────────────────────────────────────────────────────────
    #  TEXT-TO-SPEECH (runs in background thread)
    # ─────────────────────────────────────────────────────────

    def speak(self, text):
        """Speak text using TTS in a background thread (non-blocking)."""
        # Wait for any ongoing speech to finish
        if self.speak_worker and self.speak_worker.isRunning():
            self.speak_worker.wait(5000)

        self.speak_worker = SpeakWorker(text)
        self.speak_worker.started.connect(
            lambda: self.dashboard.set_radar_status("SPEAKING")
        )
        self.speak_worker.finished.connect(
            lambda: self.dashboard.set_radar_status("READY")
        )
        self.speak_worker.start()

    # ─────────────────────────────────────────────────────────
    #  SHOW THE DASHBOARD
    # ─────────────────────────────────────────────────────────

    def show(self):
        """Display the ANU dashboard window."""
        self.dashboard.show()


# ═════════════════════════════════════════════════════════════
#  APPLICATION ENTRY POINT
# ═════════════════════════════════════════════════════════════

def main():
    """Launch ANU AI Assistant."""
    # ── Enable High-DPI Scaling ─────────────────────────────
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("ANU AI Assistant")

    # ── Global Font ─────────────────────────────────────────
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # ── Create & Show ANU ───────────────────────────────────
    anu = ANUAssistant()
    anu.show()

    # ── Run Event Loop ──────────────────────────────────────
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

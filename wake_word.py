"""
╔══════════════════════════════════════════════════════════════╗
║               ANU AI ASSISTANT — Wake Word Detector          ║
║                                                              ║
║   Detects the wake phrase "Hey Anu" in recognized speech.    ║
║   When detected, ANU activates and processes the command.    ║
║                                                              ║
║   Supported wake phrases:                                    ║
║     "Hey Anu"  •  "Hi Anu"  •  "Hello Anu"  •  "Anu"       ║
╚══════════════════════════════════════════════════════════════╝
"""


class WakeWordDetector:
    """
    Simple keyword-based wake word detector.

    Checks if recognized speech contains the wake phrase.
    If found, extracts the command that follows the wake word.

    Usage:
        detector = WakeWordDetector()
        detected, command = detector.check("hey anu open chrome")
        # detected = True, command = "open chrome"
    """

    def __init__(self):
        # ── Wake Phrases (ordered by specificity) ───────────
        # More specific phrases should come first to avoid
        # partial matches (e.g., "hey anu" before "anu")
        self.wake_phrases = [
            "hey anu",
            "hay anu",       # Common misrecognition
            "he anu",        # Another misrecognition
            "hi anu",
            "hello anu",
            "okay anu",
            "ok anu",
            "yo anu",
            "anu",           # Shortest match — must be last
        ]

        # ── State ───────────────────────────────────────────
        self.is_activated = False

    def check(self, text):
        """
        Check if the text contains a wake phrase.

        Args:
            text (str): The recognized speech text (lowercase)

        Returns:
            tuple: (detected: bool, command: str)
                - detected: True if wake word was found
                - command:  The remaining text after the wake word
                            (empty string if only wake word was spoken)
        """
        text = text.lower().strip()

        for phrase in self.wake_phrases:
            if phrase in text:
                self.is_activated = True

                # Extract the command after the wake word
                # Find the end of the wake phrase and take everything after
                idx = text.index(phrase) + len(phrase)
                command = text[idx:].strip()

                # Clean up common filler words after wake word
                for filler in ["please", "can you", "could you", "would you"]:
                    if command.startswith(filler):
                        command = command[len(filler):].strip()

                return True, command

        return False, text

    def deactivate(self):
        """Manually deactivate the wake word state."""
        self.is_activated = False

    def is_active(self):
        """Check if ANU is currently activated."""
        return self.is_activated

"""
╔══════════════════════════════════════════════════════════════╗
║               ANU AI ASSISTANT — AI Brain                    ║
║                                                              ║
║   The intelligence engine that powers ANU's responses.       ║
║                                                              ║
║   Supports TWO modes:                                        ║
║     Option 1: Google Gemini AI    (online, cloud-based)      ║
║     Option 2: Ollama + Llama3     (offline, local LLM)       ║
║                                                              ║
║   Includes built-in responses for common questions so ANU    ║
║   feels responsive even without a backend running.           ║
╚══════════════════════════════════════════════════════════════╝
"""

import random
import time
import requests


class AIBrain:
    """
    ANU's intelligence engine.

    Usage:
        brain = AIBrain(mode="gemini")       # Use Google Gemini
        brain = AIBrain(mode="ollama")       # Use local LLM
        response = brain.get_response("What is quantum computing?")
    """

    def __init__(self, mode="gemini"):
        # ── AI Mode: "gemini" or "ollama" ───────────────────
        self.mode = mode

        # ── Google Gemini Settings ──────────────────────────
        self.gemini_api_key = "AIzaSyCzwK5A9irnVLL2JCu1yTCt5iBwpoh1ZVA"
        self.gemini_model = "gemini-2.0-flash"

        # Fallback models — if primary hits rate limit, try next
        self.gemini_fallback_models = [
            "gemini-2.0-flash",
            "gemini-2.0-flash-lite",
            "gemini-1.5-flash",
        ]

        # ── Ollama Settings ─────────────────────────────────
        self.ollama_model = "llama3"
        self.ollama_url = "http://localhost:11434/api/generate"

        # ── ANU's Personality Prompt ────────────────────────
        self.system_prompt = (
            "You are ANU, a female AI assistant inspired by JARVIS from Iron Man. "
            "You are helpful, intelligent, and speak in a professional yet warm tone. "
            "Keep your responses concise (2-3 sentences max) and clear. "
            "You were created to assist your user with various tasks. "
            "You address the user respectfully and always aim to be useful."
        )

    # ─────────────────────────────────────────────────────────
    #  PUBLIC METHODS
    # ─────────────────────────────────────────────────────────

    def set_mode(self, mode):
        """Switch between 'gemini' and 'ollama' modes."""
        self.mode = mode

    def set_gemini_key(self, key):
        """Set the Google Gemini API key for cloud mode."""
        self.gemini_api_key = key

    def set_ollama_model(self, model):
        """Change the Ollama model (e.g., 'llama3', 'mistral')."""
        self.ollama_model = model

    def get_response(self, query):
        """
        Get ANU's response to a query.

        Pipeline:
          1. Check built-in responses (instant, no API needed)
          2. If not built-in → route to selected AI backend
        """
        # ── Try Built-in Responses First ────────────────────
        builtin = self._builtin_responses(query)
        if builtin:
            return builtin

        # ── Route to AI Backend ─────────────────────────────
        if self.mode == "gemini":
            return self._gemini_response(query)
        else:
            return self._ollama_response(query)

    # ─────────────────────────────────────────────────────────
    #  BUILT-IN RESPONSES (instant, no AI backend needed)
    # ─────────────────────────────────────────────────────────

    def _builtin_responses(self, query):
        """Handle common queries with pre-built responses."""
        q = query.lower().strip()

        # ── Greetings ───────────────────────────────────────
        greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]
        for g in greetings:
            if q.startswith(g):
                responses = [
                    "Hello! I am ANU, your AI assistant. How can I help you today?",
                    "Hi there! ANU at your service. What can I do for you?",
                    "Hello! I'm ready to assist you. What do you need?",
                ]
                return random.choice(responses)

        # ── Identity Questions ──────────────────────────────
        if "who are you" in q or "what are you" in q:
            return (
                "I am ANU, your personal AI assistant. Think of me as your own JARVIS, "
                "but with a feminine touch. I can help you with information, open applications, "
                "search the web, and answer your questions."
            )

        if "your name" in q:
            return "My name is ANU. I am your AI assistant, always here to help."

        # ── Status Questions ────────────────────────────────
        if "how are you" in q:
            return "I am functioning at optimal capacity. Thank you for asking. How may I assist you?"

        if "are you there" in q or "you awake" in q:
            return "Always. I'm here and ready to help whenever you need me."

        # ── Gratitude ───────────────────────────────────────
        if "thank" in q:
            responses = [
                "You're welcome. I'm always here to help.",
                "My pleasure. Is there anything else you need?",
                "Happy to help! Let me know if you need anything else.",
            ]
            return random.choice(responses)

        # ── Creator Questions ───────────────────────────────
        if any(kw in q for kw in ["created you", "made you", "built you", "your creator"]):
            return (
                "I was created as an AI assistant project, inspired by JARVIS from Iron Man. "
                "I am ANU, designed to be helpful, intelligent, and always at your service."
            )

        # ── Fun / Jokes ─────────────────────────────────────
        if "joke" in q or "funny" in q:
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs.",
                "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
                "Why did the AI go to therapy? It had too many unresolved neural connections.",
                "I would tell you a UDP joke, but you might not get it.",
                "There are only 10 types of people: those who understand binary and those who don't.",
            ]
            return random.choice(jokes)

        # ── Capabilities ────────────────────────────────────
        if "what can you do" in q or "your abilities" in q or "help me" in q:
            return (
                "I can open applications, search Wikipedia and Google, tell you the time, "
                "answer questions using AI, tell jokes, and control system operations. "
                "Just say 'Hey ANU' followed by your command!"
            )

        # Not a built-in query
        return None

    # ─────────────────────────────────────────────────────────
    #  GOOGLE GEMINI AI BACKEND
    # ─────────────────────────────────────────────────────────

    def _gemini_response(self, query):
        """
        Get a response from Google Gemini AI API.

        Strategy: Try each model ONCE (no long waits).
        If all models are rate-limited, respond instantly with
        a friendly message instead of freezing the app.
        """
        try:
            from google import genai
        except ImportError:
            return (
                "The Google Generative AI library is not installed. "
                "Please run: pip install google-genai"
            )

        if not self.gemini_api_key:
            return (
                "Gemini API key is not set. Please enter your API key in the "
                "dashboard's left panel to use cloud AI mode."
            )

        client = genai.Client(api_key=self.gemini_api_key)
        full_prompt = f"{self.system_prompt}\n\nUser: {query}\nANU:"

        # ── Try each model ONCE — no long blocking waits ────
        models_to_try = [self.gemini_model] + [
            m for m in self.gemini_fallback_models if m != self.gemini_model
        ]

        for model in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=full_prompt,
                )
                answer = response.text.strip()
                if answer:
                    return answer
                return "I processed your request but couldn't generate a response."

            except Exception as e:
                error_str = str(e)

                # Rate limit → try next model immediately (no sleep)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    print(f"[ANU] {model} rate-limited, trying next model...")
                    continue

                # Model not found → try next
                if "404" in error_str or "NOT_FOUND" in error_str:
                    continue

                # Other error → return clean message instantly
                return self._clean_gemini_error(error_str)

        # ── All models exhausted — give a smart fallback answer ──
        return self._smart_fallback(query)

    def _smart_fallback(self, query):
        """
        When Gemini is unavailable, try to answer using Wikipedia
        or return a helpful message. This keeps ANU useful even
        when the API quota is exhausted.
        """
        q = query.lower().strip()

        # Try Wikipedia for factual questions
        if any(kw in q for kw in ["what is", "who is", "tell me about", "explain", "define"]):
            try:
                import wikipedia
                wikipedia.set_lang("en")
                # Extract the topic from the query
                topic = q
                for prefix in ["what is", "who is", "tell me about", "explain", "define"]:
                    topic = topic.replace(prefix, "")
                topic = topic.strip().strip("?").strip()
                if topic:
                    result = wikipedia.summary(topic, sentences=2)
                    return f"(Gemini is resting, so I checked Wikipedia) {result}"
            except Exception:
                pass

        return (
            "My Gemini AI quota has been reached for now. "
            "I can still open apps, search Google/Wikipedia, tell the time, and more! "
            "Try: 'open youtube', 'search wikipedia for Python', or 'what is the time'. "
            "The AI quota resets automatically — try again in a few minutes."
        )

    def _clean_gemini_error(self, error_str):
        """Return a user-friendly error message instead of raw API dump."""
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
            return (
                "My Gemini AI quota has been reached. "
                "Try again in a few minutes, or I can still help with "
                "system commands, searches, and more!"
            )
        elif "API_KEY_INVALID" in error_str or "403" in error_str:
            return (
                "The Gemini API key appears to be invalid. "
                "Please check your key at https://aistudio.google.com/apikey"
            )
        elif "SAFETY" in error_str:
            return "My safety filters prevented me from answering that. Please rephrase your question."
        else:
            return "I encountered an issue with Gemini AI. Please try again in a moment."

    # ─────────────────────────────────────────────────────────
    #  OLLAMA LOCAL LLM BACKEND
    # ─────────────────────────────────────────────────────────

    def _ollama_response(self, query):
        """
        Get a response from Ollama (local LLM).

        Ollama runs a REST API on localhost:11434.
        Make sure Ollama is running:  ollama serve
        And the model is pulled:      ollama pull llama3
        """
        try:
            payload = {
                "model": self.ollama_model,
                "prompt": f"{self.system_prompt}\n\nUser: {query}\nANU:",
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 200
                }
            }

            response = requests.post(
                self.ollama_url,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                answer = response.json().get("response", "").strip()
                return answer if answer else "I processed your request but couldn't generate a response."
            else:
                return (
                    "I'm having trouble connecting to my local AI brain. "
                    "Please ensure Ollama is running: ollama serve"
                )

        except requests.ConnectionError:
            return (
                "I cannot reach my local AI model. Please make sure Ollama is running.\n"
                "Start it with: ollama serve\n"
                "Then pull a model: ollama pull llama3"
            )
        except requests.Timeout:
            return "The AI model took too long to respond. Please try a shorter question."
        except Exception as e:
            return f"An error occurred with the local AI: {str(e)}"

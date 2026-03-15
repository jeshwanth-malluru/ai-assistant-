"""
╔══════════════════════════════════════════════════════════════╗
║               ANU AI ASSISTANT — System Commands             ║
║                                                              ║
║   Controls system-level actions:                             ║
║     • Open applications (Chrome, VS Code, Notepad, etc.)     ║
║     • Open websites (YouTube, Google, GitHub)                ║
║     • Search Wikipedia and Google                            ║
║     • Get time, date, and system information                 ║
║     • Shutdown / restart the computer                        ║
╚══════════════════════════════════════════════════════════════╝
"""

import subprocess
import os
import platform
import datetime
import webbrowser


class SystemCommands:
    """
    Handles system-level commands for ANU.

    Usage:
        cmds = SystemCommands()
        result = cmds.execute("open chrome")
        result = cmds.execute("what is the time")
        result = cmds.execute("search wikipedia for python")
    """

    def __init__(self):
        # ── Known Applications (name → executable) ──────────
        # Add more apps here as needed!
        self.apps = {
            "chrome":              "chrome",
            "google chrome":       "chrome",
            "firefox":             "firefox",
            "edge":                "msedge",
            "notepad":             "notepad",
            "calculator":          "calc",
            "file explorer":       "explorer",
            "explorer":            "explorer",
            "vs code":             "code",
            "visual studio code":  "code",
            "vscode":              "code",
            "command prompt":      "cmd",
            "cmd":                 "cmd",
            "powershell":          "powershell",
            "task manager":        "taskmgr",
            "paint":               "mspaint",
            "word":                "winword",
            "excel":               "excel",
            "powerpoint":          "powerpnt",
            "spotify":             "spotify",
            "discord":             "discord",
            "steam":               "steam",
            "terminal":            "wt",  # Windows Terminal
        }

        # ── Known Websites ──────────────────────────────────
        self.websites = {
            "youtube":    "https://www.youtube.com",
            "google":     "https://www.google.com",
            "github":     "https://www.github.com",
            "gmail":      "https://mail.google.com",
            "twitter":    "https://www.twitter.com",
            "reddit":     "https://www.reddit.com",
            "linkedin":   "https://www.linkedin.com",
            "stackoverflow": "https://stackoverflow.com",
            "chatgpt":    "https://chat.openai.com",
        }

    # ─────────────────────────────────────────────────────────
    #  MAIN COMMAND ROUTER
    # ─────────────────────────────────────────────────────────

    def execute(self, command):
        """
        Parse and execute a command.

        Returns:
            str  — Response message if command was handled
            None — If not a recognized system command
        """
        cmd = command.lower().strip()

        # ── Open App / Website ──────────────────────────────
        if cmd.startswith("open "):
            target = cmd[5:].strip()
            return self._open(target)

        # ── Time & Date ─────────────────────────────────────
        if any(kw in cmd for kw in ["what time", "current time", "tell me the time", "what's the time"]):
            return self._get_time()

        if any(kw in cmd for kw in ["what date", "today's date", "what day"]):
            return self._get_date()

        if "time" in cmd and ("what" in cmd or "tell" in cmd):
            return self._get_time()

        # ── Wikipedia Search ────────────────────────────────
        if "wikipedia" in cmd:
            topic = (cmd
                     .replace("search wikipedia for", "")
                     .replace("search wikipedia", "")
                     .replace("wikipedia", "")
                     .replace("look up", "")
                     .strip())
            if topic:
                return self._search_wikipedia(topic)

        # ── Google Search ───────────────────────────────────
        if cmd.startswith("search ") or cmd.startswith("google "):
            query = (cmd
                     .replace("search google for", "")
                     .replace("google search for", "")
                     .replace("search for", "")
                     .replace("search", "")
                     .replace("google", "")
                     .strip())
            if query:
                return self._search_google(query)

        # ── System Info ─────────────────────────────────────
        if "system info" in cmd or "system information" in cmd:
            return self._get_system_info()

        # ── Shutdown & Restart ──────────────────────────────
        if "shutdown" in cmd:
            return self._shutdown()

        if "restart" in cmd or "reboot" in cmd:
            return self._restart()

        # ── Exit Program ────────────────────────────────────
        if cmd in ("exit", "quit", "bye", "goodbye", "close", "stop"):
            return "EXIT_PROGRAM"

        # Not a system command → return None so AI brain handles it
        return None

    # ─────────────────────────────────────────────────────────
    #  OPEN APPS & WEBSITES
    # ─────────────────────────────────────────────────────────

    def _open(self, target):
        """Open an application or website."""
        target_lower = target.lower().strip()

        # ── Check Known Websites First ──────────────────────
        for name, url in self.websites.items():
            if name in target_lower:
                webbrowser.open(url)
                return f"Opening {name.title()} for you."

        # ── Check Known Applications ────────────────────────
        if target_lower in self.apps:
            try:
                subprocess.Popen(
                    self.apps[target_lower],
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                return f"Opening {target.title()} for you."
            except Exception as e:
                return f"I couldn't open {target}. Error: {e}"

        # ── Try Opening as Direct Command ───────────────────
        try:
            subprocess.Popen(
                target,
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return f"Attempting to open {target}."
        except Exception:
            # ── Last Resort: Open as Web Search ─────────────
            webbrowser.open(f"https://www.google.com/search?q={target}")
            return f"I couldn't find '{target}' as an app. Searching Google instead."

    # ─────────────────────────────────────────────────────────
    #  TIME & DATE
    # ─────────────────────────────────────────────────────────

    def _get_time(self):
        """Return the current time in a readable format."""
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        return f"The current time is {time_str}."

    def _get_date(self):
        """Return today's date in a readable format."""
        now = datetime.datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        return f"Today is {date_str}."

    # ─────────────────────────────────────────────────────────
    #  WEB SEARCHES
    # ─────────────────────────────────────────────────────────

    def _search_wikipedia(self, topic):
        """Search Wikipedia for a topic. Falls back to browser if library missing."""
        try:
            import wikipedia
            wikipedia.set_lang("en")
            result = wikipedia.summary(topic, sentences=2)
            return f"According to Wikipedia: {result}"
        except ImportError:
            webbrowser.open(f"https://en.wikipedia.org/wiki/{topic}")
            return f"Opening Wikipedia for '{topic}'. Install the wikipedia package for inline results."
        except Exception:
            webbrowser.open(f"https://en.wikipedia.org/wiki/{topic}")
            return f"I've opened Wikipedia for '{topic}' in your browser."

    def _search_google(self, query):
        """Open a Google search in the default browser."""
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return f"Searching Google for '{query}'."

    # ─────────────────────────────────────────────────────────
    #  SYSTEM INFORMATION
    # ─────────────────────────────────────────────────────────

    def _get_system_info(self):
        """Gather and return system information."""
        info_parts = [
            f"Operating System: {platform.system()} {platform.release()} ({platform.version()})",
            f"Machine: {platform.machine()}",
            f"Processor: {platform.processor()}",
            f"Computer Name: {platform.node()}",
            f"Python Version: {platform.python_version()}",
        ]
        return "Here is your system information:\n" + "\n".join(info_parts)

    # ─────────────────────────────────────────────────────────
    #  POWER CONTROLS (with safety delay)
    # ─────────────────────────────────────────────────────────

    def _shutdown(self):
        """Schedule a system shutdown in 60 seconds."""
        if platform.system() == "Windows":
            os.system("shutdown /s /t 60")
            return (
                "System will shut down in 60 seconds. "
                "To cancel, open Command Prompt and run: shutdown /a"
            )
        elif platform.system() == "Linux":
            os.system("shutdown -h +1")
            return "System will shut down in 1 minute."
        return "Shutdown command is not supported on this platform."

    def _restart(self):
        """Schedule a system restart in 60 seconds."""
        if platform.system() == "Windows":
            os.system("shutdown /r /t 60")
            return (
                "System will restart in 60 seconds. "
                "To cancel, open Command Prompt and run: shutdown /a"
            )
        elif platform.system() == "Linux":
            os.system("shutdown -r +1")
            return "System will restart in 1 minute."
        return "Restart command is not supported on this platform."

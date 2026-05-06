"""
Text-to-Speech narration module (Innovation / Additional Tools rubric).

Uses macOS `say` command — much higher quality than pyttsx3.
Falls back to pyttsx3 on non-macOS platforms.

Features:
  - Toggle on/off mid-game with /tts
  - Skippable: any new player input immediately kills current speech
  - Fast rate (220 WPM) — snappy, not sluggish
"""

import subprocess
import threading
import sys
from typing import Optional


class TTSEngine:
    """
    Speaks text in a background subprocess so the game loop is never blocked.
    Calling stop() or speak_async() while speech is running kills the old one first.
    """

    DM_VOICE  = "Daniel"    # macOS male voice (deep, clear)
    NPC_VOICE = "Samantha"  # macOS female voice
    RATE      = 220         # words per minute — comfortable but not slow

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._proc: Optional[subprocess.Popen] = None
        self._lock  = threading.Lock()
        self._is_mac = sys.platform == "darwin"

        if not self._is_mac:
            self._init_pyttsx3()

    # ── pyttsx3 fallback (non-macOS) ──────────────────────────────────────────

    def _init_pyttsx3(self):
        try:
            import pyttsx3
            self._px = pyttsx3.init()
            self._px.setProperty("rate", self.RATE)
        except Exception:
            self._px = None
            self.enabled = False

    # ── macOS `say` backend ───────────────────────────────────────────────────

    def _say(self, text: str, voice: str):
        """Spawn a `say` subprocess and store it so it can be killed."""
        # Kill any currently running speech first
        self.stop()
        try:
            proc = subprocess.Popen(
                ["say", "-v", voice, "-r", str(self.RATE), text],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            with self._lock:
                self._proc = proc
            proc.wait()  # block inside the background thread until done
            with self._lock:
                if self._proc is proc:
                    self._proc = None
        except FileNotFoundError:
            pass  # `say` not found — silently skip

    # ── Public API ────────────────────────────────────────────────────────────

    def speak_async(self, text: str, mode: str = "dm", npc_name: str = ""):
        """
        Speak in a background thread — returns immediately.
        Any previous speech is cut off first.
        mode: 'dm' | 'npc'
        """
        if not self.enabled:
            return
        voice = self.NPC_VOICE if mode == "npc" else self.DM_VOICE
        if self._is_mac:
            t = threading.Thread(target=self._say, args=(text, voice), daemon=True)
            t.start()
        else:
            if hasattr(self, "_px") and self._px:
                def _speak():
                    self._px.say(text)
                    self._px.runAndWait()
                threading.Thread(target=_speak, daemon=True).start()

    def stop(self):
        """Kill any currently playing speech immediately."""
        with self._lock:
            proc = self._proc
            self._proc = None
        if proc and proc.poll() is None:
            try:
                proc.kill()
            except Exception:
                pass

    def toggle(self) -> bool:
        """Toggle TTS on/off. Returns new state."""
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop()
        return self.enabled


# ── Module-level singleton ────────────────────────────────────────────────────

_engine: Optional[TTSEngine] = None


def get_engine() -> TTSEngine:
    global _engine
    if _engine is None:
        _engine = TTSEngine(enabled=True)
    return _engine

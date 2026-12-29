import array
import math
import random

import pygame

RATE = 22050

# Fréquences des notes (Hz)
G3, C4, E4, G4 = 196.0, 261.6, 329.6, 392.0
C5, E5, G5, C6, E6 = 523.25, 659.25, 783.99, 1046.5, 1318.5


def _synth(notes, channels):
    """Génère un son à partir d'une liste de notes.

    Chaque note : (début, durée, fréquence départ, fréquence fin, onde, volume)
    Ondes : sine, tri, square, noise.
    """
    length = max(s + d for s, d, *_ in notes) + 0.02
    total = int(length * RATE)
    mix = [0.0] * total
    for start, dur, f0, f1, wave, vol in notes:
        first = int(start * RATE)
        count = int(dur * RATE)
        phase = 0.0
        low = 0.0
        for i in range(count):
            if first + i >= total:
                break
            t = i / count
            freq = f0 + (f1 - f0) * t
            phase += freq / RATE
            ph = phase % 1.0
            if wave == "sine":
                v = math.sin(2 * math.pi * ph)
            elif wave == "tri":
                v = 4 * abs(ph - 0.5) - 1
            elif wave == "square":
                v = 1.0 if ph < 0.5 else -1.0
            else:  # bruit filtré (freq = brillance)
                low += (random.uniform(-1, 1) - low) * min(1.0, freq / RATE * 6.3)
                v = max(-1.0, min(1.0, low * 3))
            env = min(1.0, i / (0.004 * RATE)) * math.exp(-4.2 * t)
            mix[first + i] += v * env * vol

    data = array.array("h")
    for value in mix:
        sample = int(max(-1.0, min(1.0, value)) * 30000)
        for _ in range(channels):
            data.append(sample)
    return pygame.mixer.Sound(buffer=data.tobytes())


def _arpeggio(freqs, step, dur, wave, vol, offset=0.0):
    return [(offset + i * step, dur, f, f, wave, vol) for i, f in enumerate(freqs)]


class SoundManager:
    """Bruitages générés par code (aucun fichier audio nécessaire)."""

    def __init__(self):
        self._sounds = {}
        self._muted = False
        self._enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(RATE, -16, 1, 512)
            channels = pygame.mixer.get_init()[2]
            pygame.mixer.set_num_channels(16)
            self._build(channels)
            self._enabled = True
        except (pygame.error, NotImplementedError):
            self._enabled = False  # pas de carte son : le jeu reste muet

    @property
    def sounds(self):
        """Retourne les sons (lecture seule)."""
        return self._sounds.copy()

    @property
    def muted(self):
        """Retourne si le son est coupé."""
        return self._muted

    @property
    def enabled(self):
        """Retourne si le son est activé."""
        return self._enabled

    def _build(self, ch):
        thud = (0, 0.12, 140, 60, "sine", 0.7)
        scale = [C5, E5, G5, C6, E6]
        defs = {
            "move": [(0, 0.035, 420, 380, "tri", 0.16)],
            "rotate": [(0, 0.07, 480, 720, "tri", 0.26)],
            "hold": [(0, 0.05, 500, 350, "sine", 0.3), (0.05, 0.08, 350, 520, "sine", 0.3)],
            "land": [thud, (0, 0.04, 1500, 1500, "noise", 0.22)],
            "drop": [(0, 0.18, 170, 40, "sine", 0.9), (0, 0.1, 2500, 600, "noise", 0.35)],
            "level": _arpeggio(scale, 0.08, 0.22, "square", 0.16, 0.4),
            "start": _arpeggio([C5, G5, C6], 0.07, 0.16, "tri", 0.35),
            "gameover": _arpeggio([G4, E4, C4, G3], 0.24, 0.4, "square", 0.2),
        }
        for n in range(1, 5):
            notes = [thud] + _arpeggio(scale[: n + 1], 0.07, 0.2, "tri", 0.38)
            if n == 4:  # TETRIS : accord brillant final
                notes += [(0.34, 0.6, f, f, "sine", 0.26) for f in (C5, G5, C6)]
            defs[f"clear{n}"] = notes
        for name, notes in defs.items():
            sound = _synth(notes, ch)
            sound.set_volume(0.6)
            self._sounds[name] = sound

    def play(self, name):
        if self._enabled and not self._muted and name in self._sounds:
            self._sounds[name].play()

    def toggle(self):
        self._muted = not self._muted
        if self._muted:
            pygame.mixer.stop()
        return self._muted

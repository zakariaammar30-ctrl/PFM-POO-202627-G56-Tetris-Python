import json

from .settings import SAVE_FILE


class ScoreManager:
    """Centralise le score, les lignes, les combos, le niveau et le record."""

    LINE_POINTS = {
        1: 100,
        2: 300,
        3: 500,
        4: 800,
    }

    def __init__(self, best=0, lines_per_level=10, multiplier=1.0):
        self._score = 0
        self._lines = 0
        self._level = 1
        self._combo = -1
        self._best = best
        self._lines_per_level = lines_per_level
        self._multiplier = multiplier

    @property
    def score(self):
        """Retourne le score actuel."""
        return self._score

    @property
    def lines(self):
        """Retourne le nombre de lignes effacées."""
        return self._lines

    @property
    def level(self):
        """Retourne le niveau actuel."""
        return self._level

    @property
    def combo(self):
        """Retourne le combo actuel."""
        return self._combo

    @property
    def best(self):
        """Retourne le meilleur score."""
        return self._best

    @best.setter
    def best(self, value):
        """Définit le meilleur score avec validation."""
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError("best doit être un nombre positif")
        self._best = int(value)

    @property
    def lines_per_level(self):
        """Retourne le nombre de lignes par niveau."""
        return self._lines_per_level

    @property
    def multiplier(self):
        """Retourne le multiplicateur de score."""
        return self._multiplier

    def add_lines(self, count):
        if count == 0:
            self._combo = -1
            return

        self._combo += 1
        base = self.LINE_POINTS.get(count, count * 200)
        combo_bonus = max(0, self._combo) * 50
        self._score += int((base + combo_bonus) * self._level * self._multiplier)
        self._lines += count
        self._level = 1 + self._lines // self._lines_per_level

    def add_soft_drop(self, cells=1):
        self._score += cells

    def add_hard_drop(self, cells):
        self._score += cells * 2

    @property
    def level_progress(self):
        """Avancement (0.0 à 1.0) vers le niveau suivant."""
        return (self._lines % self._lines_per_level) / self._lines_per_level

    def is_record(self):
        return self._score > self._best

    # --- Sauvegarde des meilleurs scores (un par difficulté) ------------
    @staticmethod
    def load_all():
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                best = json.load(file).get("best", {})
                return best if isinstance(best, dict) else {}
        except (OSError, ValueError, TypeError, AttributeError):
            return {}

    @staticmethod
    def save_all(bests):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as file:
                json.dump({"best": bests}, file)
        except OSError:
            pass

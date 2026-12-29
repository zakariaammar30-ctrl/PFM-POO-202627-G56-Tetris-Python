import random

from .settings import COLORS, COLS

# Chaque forme est composée de quatre coordonnées (colonne, ligne).
SHAPES = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "O": [(1, 0), (2, 0), (1, 1), (2, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}


class Piece:
    """Représente une pièce Tetris et ses déplacements."""

    def __init__(self, shape=None):
        self._shape = shape or random.choice(list(SHAPES.keys()))
        self._blocks = SHAPES[self._shape][:]
        self._color = COLORS[self._shape]
        self._x = COLS // 2 - 2
        self._y = 0

    @property
    def shape(self):
        """Retourne la forme de la pièce."""
        return self._shape

    @property
    def blocks(self):
        """Retourne les blocs de la pièce."""
        return self._blocks

    @property
    def color(self):
        """Retourne la couleur de la pièce."""
        return self._color

    @property
    def x(self):
        """Retourne la position X de la pièce."""
        return self._x

    @x.setter
    def x(self, value):
        """Définit la position X de la pièce avec validation."""
        if not isinstance(value, int):
            raise TypeError("x doit être un entier")
        self._x = value

    @property
    def y(self):
        """Retourne la position Y de la pièce."""
        return self._y

    @y.setter
    def y(self, value):
        """Définit la position Y de la pièce avec validation."""
        if not isinstance(value, int):
            raise TypeError("y doit être un entier")
        self._y = value

    def cells(self, x_offset=0, y_offset=0, blocks=None):
        """Retourne les positions absolues des quatre blocs."""
        current_blocks = self._blocks if blocks is None else blocks
        return [(self._x + x + x_offset, self._y + y + y_offset) for x, y in current_blocks]

    def move(self, dx, dy):
        self._x += dx
        self._y += dy

    def rotated_blocks(self):
        """Calcule une rotation de 90 degrés sans modifier la pièce."""
        if self.shape == "O":
            return self.blocks[:]

        # Rotation autour d'une boîte carrée, puis normalisation.
        max_coord = max(max(x, y) for x, y in self.blocks)
        rotated = [(max_coord - y, x) for x, y in self.blocks]
        min_x = min(x for x, _ in rotated)
        min_y = min(y for _, y in rotated)
        return [(x - min_x, y - min_y) for x, y in rotated]

    def rotate(self):
        self._blocks = self.rotated_blocks()


class PieceBag:
    """Générateur "7-bag" : chaque série de 7 pièces contient les 7 formes.

    C'est le système officiel des Tetris modernes : il évite les longues
    séries sans la pièce « I » et rend le jeu plus équitable.
    """

    def __init__(self):
        self._bag = []

    @property
    def bag(self):
        """Retourne le sac de pièces (lecture seule)."""
        return self._bag[:]

    def draw(self):
        if not self._bag:
            self._bag = list(SHAPES.keys())
            random.shuffle(self._bag)
        return Piece(self._bag.pop())

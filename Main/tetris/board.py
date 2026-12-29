from .settings import COLS, ROWS


class Board:
    """Gère la grille, les collisions, le verrouillage et les lignes."""

    def __init__(self):
        self._width = COLS
        self._height = ROWS
        self._grid = [[None for _ in range(self._width)] for _ in range(self._height)]
        # Lignes supprimées au dernier appel : [(numéro, couleurs), ...]
        self._last_cleared = []

    @property
    def width(self):
        """Retourne la largeur de la grille."""
        return self._width

    @property
    def height(self):
        """Retourne la hauteur de la grille."""
        return self._height

    @property
    def grid(self):
        """Retourne une copie de la grille (lecture seule)."""
        return [row[:] for row in self._grid]

    @property
    def last_cleared(self):
        """Retourne les lignes supprimées au dernier appel."""
        return self._last_cleared[:]

    def is_valid(self, piece, dx=0, dy=0, blocks=None):
        """Vérifie si la pièce peut occuper sa nouvelle position."""
        cells = piece.cells(dx, dy, blocks)

        for x, y in cells:
            if x < 0 or x >= self._width or y >= self._height:
                return False
            if y >= 0 and self._grid[y][x] is not None:
                return False

        return True

    def lock_piece(self, piece):
        """Fixe les blocs de la pièce dans la grille."""
        for x, y in piece.cells():
            if y < 0:
                return False
            self._grid[y][x] = piece.color
        return True

    def clear_lines(self):
        """Supprime les lignes pleines et retourne leur nombre."""
        self._last_cleared = [
            (y, row[:]) for y, row in enumerate(self._grid) if all(cell is not None for cell in row)
        ]
        remaining = [row for row in self._grid if any(cell is None for cell in row)]
        removed = self._height - len(remaining)

        for _ in range(removed):
            remaining.insert(0, [None for _ in range(self._width)])

        self._grid = remaining
        return removed

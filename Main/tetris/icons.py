import math

import pygame

SCALE = 4  # les icônes sont dessinées 4x plus grandes puis réduites (anticrénelage)


class Icons:
    """Icônes vectorielles dessinées en code (aucune image externe).

    Chaque icône est conçue sur une grille de 100 x 100, puis redimensionnée
    à la taille voulue et mise en cache.
    """

    def __init__(self):
        self._cache = {}

    @property
    def cache(self):
        """Retourne le cache d'icônes (lecture seule)."""
        return self._cache.copy()

    def get(self, name, size, color=(255, 255, 255)):
        key = (name, size, color)
        if key not in self._cache:
            self._cache[key] = self._build(name, size, color)
        return self._cache[key]

    # ------------------------------------------------------------------
    def _build(self, name, size, color):
        big = size * SCALE
        surf = pygame.Surface((big, big), pygame.SRCALPHA)
        k = big / 100.0

        def pts(points):
            return [(x * k, y * k) for x, y in points]

        def rect(x, y, w, h):
            return pygame.Rect(x * k, y * k, w * k, h * k)

        def poly(points, col=color):
            pygame.draw.polygon(surf, col, pts(points))

        def stroke(points, width):
            """Ligne épaisse aux extrémités arrondies."""
            scaled = pts(points)
            pygame.draw.lines(surf, color, False, scaled, int(width * k))
            for p in scaled:
                pygame.draw.circle(surf, color, p, width * k / 2)

        if name == "trophy":
            poly(
                [
                    (26, 8),
                    (74, 8),
                    (74, 40),
                    (65, 62),
                    (55, 68),
                    (55, 78),
                    (70, 84),
                    (70, 92),
                    (30, 92),
                    (30, 84),
                    (45, 78),
                    (45, 68),
                    (35, 62),
                    (26, 40),
                ]
            )
            pygame.draw.ellipse(surf, color, rect(6, 14, 26, 32), int(7 * k))
            pygame.draw.ellipse(surf, color, rect(68, 14, 26, 32), int(7 * k))
        elif name == "bolt":
            poly([(60, 4), (20, 56), (46, 56), (38, 96), (82, 38), (54, 38)])
        elif name == "lines":
            for i, width in enumerate((76, 76, 52)):
                pygame.draw.rect(
                    surf, color, rect(12, 16 + i * 26, width, 17), border_radius=int(5 * k)
                )
        elif name == "star":
            points = []
            for i in range(10):
                radius = 46 if i % 2 == 0 else 20
                angle = -math.pi / 2 + i * math.pi / 5
                points.append((50 + radius * math.cos(angle), 54 + radius * math.sin(angle)))
            poly(points)
        elif name == "hold":
            pygame.draw.rect(
                surf, color, rect(12, 12, 76, 76), int(8 * k), border_radius=int(16 * k)
            )
            pygame.draw.rect(surf, color, rect(36, 36, 28, 28), border_radius=int(7 * k))
        elif name == "next":
            stroke([(22, 20), (52, 50), (22, 80)], 13)
            stroke([(52, 20), (82, 50), (52, 80)], 13)
        elif name == "flame":
            poly(
                [
                    (52, 2),
                    (74, 30),
                    (88, 58),
                    (82, 82),
                    (62, 96),
                    (38, 96),
                    (18, 82),
                    (12, 58),
                    (28, 38),
                    (38, 50),
                    (40, 24),
                ]
            )
            inner = tuple(min(255, c + 90) for c in color)
            poly([(52, 52), (66, 68), (62, 86), (50, 92), (38, 86), (36, 68)], inner)
        elif name in ("arrow_up", "arrow_down", "arrow_left", "arrow_right"):
            poly([(50, 10), (88, 54), (63, 54), (63, 90), (37, 90), (37, 54), (12, 54)])
            angle = {"arrow_up": 0, "arrow_left": 90, "arrow_down": 180, "arrow_right": -90}[name]
            surf = pygame.transform.rotate(surf, angle)
        elif name == "rotate":
            end = 315
            prev = None
            for a in range(35, end + 1, 3):
                x = 50 + 30 * math.cos(math.radians(a))
                y = 50 + 30 * math.sin(math.radians(a))
                pygame.draw.circle(surf, color, (x * k, y * k), 6.5 * k)
                prev = (x, y)
            ar = math.radians(end)
            tx, ty = -math.sin(ar), math.cos(ar)  # tangente
            nx, ny = math.cos(ar), math.sin(ar)  # normale
            ex, ey = prev
            poly(
                [
                    (ex + nx * 17, ey + ny * 17),
                    (ex - nx * 17, ey - ny * 17),
                    (ex + tx * 22, ey + ty * 22),
                ]
            )
        elif name == "drop":
            stroke([(24, 16), (50, 42), (76, 16)], 12)
            stroke([(24, 42), (50, 68), (76, 42)], 12)
            pygame.draw.rect(surf, color, rect(20, 82, 60, 11), border_radius=int(5 * k))
        elif name == "pause":
            pygame.draw.rect(surf, color, rect(22, 14, 20, 72), border_radius=int(6 * k))
            pygame.draw.rect(surf, color, rect(58, 14, 20, 72), border_radius=int(6 * k))
        elif name == "play":
            poly([(26, 12), (26, 88), (88, 50)])
        else:
            raise ValueError(f"Icône inconnue : {name}")

        return pygame.transform.smoothscale(surf, (size, size))

import random

from .game_component import GameComponent


class Effects(GameComponent):
    """Gère les effets visuels : particules, flashs, traînées et bannières.

    Toutes les positions sont exprimées en pixels, relativement au coin
    supérieur gauche de la grille. Le Renderer se charge de les dessiner.
    """

    LINE_NAMES = {1: "SIMPLE", 2: "DOUBLE", 3: "TRIPLE", 4: "TETRIS !"}

    def __init__(self, cell_size):
        super().__init__()
        self._cell = cell_size
        self.reset()

    @property
    def cell(self):
        """Retourne la taille des cellules."""
        return self._cell

    @property
    def particles(self):
        """Retourne la liste des particules (lecture seule)."""
        return self._particles[:]

    @property
    def drop_trails(self):
        """Retourne la liste des traînées de chute (lecture seule)."""
        return self._drop_trails[:]

    @property
    def flashes(self):
        """Retourne la liste des flashs (lecture seule)."""
        return self._flashes[:]

    @property
    def banners(self):
        """Retourne la liste des bannières (lecture seule)."""
        return self._banners[:]

    @property
    def shake(self):
        """Retourne l'intensité du tremblement."""
        return self._shake

    def reset(self):
        self._particles = []
        self._drop_trails = []
        self._flashes = []
        self._banners = []
        self._shake = 0.0

    # --- Déclencheurs -------------------------------------------------
    def hard_drop(self, cells, distance, color):
        """Traînée lumineuse laissée par une chute instantanée."""
        if distance <= 0:
            return
        tops = {}
        for x, y in cells:
            tops[x] = min(y, tops.get(x, y))
        for x, y in tops.items():
            self._drop_trails.append(
                {"x": x, "y": y, "length": distance, "color": color, "age": 0.0}
            )
        self._shake = max(self._shake, 4.0 + min(distance, 12) * 0.25)

    def line_clear(self, cleared_rows, count):
        """Flash + explosion de particules sur les lignes supprimées."""
        size = self._cell
        for y, colors in cleared_rows:
            self._flashes.append({"y": y, "age": 0.0})
            for x, color in enumerate(colors):
                for _ in range(3):
                    self._particles.append(
                        {
                            "x": x * size + size / 2,
                            "y": y * size + size / 2,
                            "vx": random.uniform(-170, 170),
                            "vy": random.uniform(-300, -40),
                            "age": 0.0,
                            "life": random.uniform(0.55, 1.0),
                            "size": random.randint(3, 7),
                            "color": color,
                        }
                    )
        self._shake = max(self._shake, 5.0 + count * 2.5)
        color = (255, 215, 30) if count < 4 else (30, 200, 255)
        self.add_banner(self.LINE_NAMES.get(count, f"x{count}"), color)

    def add_banner(self, text, color, duration=1.5):
        self._banners.append({"text": text, "color": color, "age": 0.0, "duration": duration})

    # --- Mise à jour --------------------------------------------------
    def update(self, dt):
        for p in self._particles:
            p["age"] += dt
            p["vy"] += 760 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
        self._particles = [p for p in self._particles if p["age"] < p["life"]]

        for t in self._drop_trails:
            t["age"] += dt
        self._drop_trails = [t for t in self._drop_trails if t["age"] < 0.32]

        for f in self._flashes:
            f["age"] += dt
        self._flashes = [f for f in self._flashes if f["age"] < 0.3]

        for b in self._banners:
            b["age"] += dt
        self._banners = [b for b in self._banners if b["age"] < b["duration"]]

        self._shake = max(0.0, self._shake - 38 * dt)

    def shake_offset(self):
        if self._shake <= 0.2:
            return 0, 0
        s = self._shake
        return random.uniform(-s, s) * 0.6, random.uniform(-s, s) * 0.6

    def get_info(self):
        """Retourne des informations spécifiques sur les effets.

        Returns:
            dict: Informations sur l'état des effets (particules, flashs, etc.)
        """
        return {
            "type": self.__class__.__name__,
            "cell_size": self._cell,
            "particles_count": len(self._particles),
            "drop_trails_count": len(self._drop_trails),
            "flashes_count": len(self._flashes),
            "banners_count": len(self._banners),
            "shake_intensity": round(self._shake, 2),
        }

import math
import os
import random

import pygame

from .game_component import GameComponent
from .icons import Icons
from .settings import (
    ACCENT_COLOR,
    BG_BOTTOM,
    BG_CELL,
    BG_TOP,
    BOARD_BORDER,
    BOARD_H,
    BOARD_W,
    BOARD_X,
    BOARD_Y,
    CELL_EMPTY,
    CELL_SIZE,
    COLORS,
    COLS,
    CYAN,
    DIFFICULTIES,
    FONT_DIR,
    GRID_GAP,
    HEIGHT,
    LEFT_X,
    MUTED_COLOR,
    PANEL_BORDER,
    PANEL_FILL,
    PANEL_W,
    RIGHT_X,
    ROWS,
    TEXT_COLOR,
    TITLE_COLOR,
    TITLE_SHADOW,
    WIDTH,
)

S = CELL_SIZE
BG_STEP = 36  # taille des cases du décor


def lighten(color, amount):
    return tuple(int(c + (255 - c) * amount) for c in color)


def darken(color, amount):
    return tuple(int(c * (1 - amount)) for c in color)


class Renderer(GameComponent):
    """Dessine le décor, la grille, les pièces, les panneaux et les effets."""

    def __init__(self, screen, effects):
        super().__init__()
        self._screen = screen
        self._effects = effects
        self._icons = Icons()
        self._time = 0.0
        self._fonts = {}
        self._blocks = {}
        self._ghosts = {}
        self._trails = {}
        self._panels = {}

        self._background = self._build_background()
        self._empty_board = self._build_empty_board()
        self._fx = pygame.Surface((BOARD_W, BOARD_H), pygame.SRCALPHA)
        self._streaks = [self._new_streak(True) for _ in range(16)]

    @property
    def screen(self):
        """Retourne l'écran Pygame."""
        return self._screen

    @property
    def effects(self):
        """Retourne l'objet Effects."""
        return self._effects

    @property
    def icons(self):
        """Retourne l'objet Icons."""
        return self._icons

    @property
    def time(self):
        """Retourne le temps écoulé."""
        return self._time

    @property
    def fonts(self):
        """Retourne le cache de polices (lecture seule)."""
        return self._fonts.copy()

    @property
    def blocks(self):
        """Retourne le cache de blocs (lecture seule)."""
        return self._blocks.copy()

    @property
    def ghosts(self):
        """Retourne le cache de fantômes (lecture seule)."""
        return self._ghosts.copy()

    @property
    def trails(self):
        """Retourne le cache de traînées (lecture seule)."""
        return self._trails.copy()

    @property
    def panels(self):
        """Retourne le cache de panneaux (lecture seule)."""
        return self._panels.copy()

    @property
    def background(self):
        """Retourne le fond d'écran."""
        return self._background

    @property
    def empty_board(self):
        """Retourne la grille vide."""
        return self._empty_board

    @property
    def fx(self):
        """Retourne la surface d'effets."""
        return self._fx

    @property
    def streaks(self):
        """Retourne la liste des streaks (lecture seule)."""
        return self._streaks[:]

    # ------------------------------------------------------------------
    # Outils : polices et texte
    # ------------------------------------------------------------------
    def font(self, name, size, bold=False):
        key = (name, size, bold)
        if key not in self._fonts:
            files = {
                "title": "Orbitron.ttf",
                "ui": "Rajdhani-Bold.ttf",
                "text": "Rajdhani-Medium.ttf",
                "pixel": "PressStart2P.ttf",
            }
            path = os.path.join(FONT_DIR, files[name])
            try:
                font = pygame.font.Font(path, size)
            except (OSError, FileNotFoundError):
                font = pygame.font.SysFont("arial", size, bold=True)
            font.set_bold(bold)
            self._fonts[key] = font
        return self._fonts[key]

    def fit_font(self, name, text, max_width, size, bold=False):
        while size > 10 and self.font(name, size, bold).size(text)[0] > max_width:
            size -= 1
        return self.font(name, size, bold)

    def text(self, content, font, color, pos, anchor="topleft", surface=None):
        target = surface or self._screen
        image = font.render(str(content), True, color)
        rect = image.get_rect(**{anchor: pos})
        target.blit(image, rect)
        return rect

    def glow_text(self, content, font, color, glow=3):
        """Retourne une surface de texte avec halo lumineux."""
        base = font.render(str(content), True, color)
        pad = glow + 3
        w, h = base.get_size()
        surf = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
        halo = base.copy()
        halo.set_alpha(48)
        for dx in range(-glow, glow + 1):
            for dy in range(-glow, glow + 1):
                if dx * dx + dy * dy <= glow * glow and (dx or dy):
                    surf.blit(halo, (pad + dx, pad + dy))
        surf.blit(base, (pad, pad))
        return surf

    # ------------------------------------------------------------------
    # Décor animé
    # ------------------------------------------------------------------
    def _build_background(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
            pygame.draw.line(surf, color, (0, y), (WIDTH, y))
        for gx in range(0, WIDTH, BG_STEP):
            for gy in range(0, HEIGHT, BG_STEP):
                t = gy / HEIGHT
                shade = tuple(int(BG_CELL[i] * (0.45 + 0.55 * t)) for i in range(3))
                pygame.draw.rect(
                    surf, shade, (gx + 2, gy + 2, BG_STEP - 4, BG_STEP - 4), border_radius=3
                )
        return surf

    def _new_streak(self, initial=False):
        length = random.randint(4, 9)
        return {
            "col": random.randint(0, WIDTH // BG_STEP),
            "y": random.uniform(-200, HEIGHT) if initial else random.uniform(-300, -BG_STEP),
            "speed": random.uniform(90, 260),
            "length": length,
            "color": random.choice(list(COLORS.values())),
        }

    def reset(self):
        self._time = 0.0
        self._streaks = [self._new_streak(True) for _ in range(16)]

    def update(self, dt):
        self._time += dt
        for streak in self._streaks:
            streak["y"] += streak["speed"] * dt
            if streak["y"] - streak["length"] * BG_STEP > HEIGHT:
                streak.update(self._new_streak())

    def get_info(self):
        """Retourne des informations spécifiques sur le rendu.

        Returns:
            dict: Informations sur l'état du rendu (temps, caches, etc.)
        """
        return {
            "type": self.__class__.__name__,
            "time_elapsed": round(self._time, 2),
            "fonts_cached": len(self._fonts),
            "blocks_cached": len(self._blocks),
            "ghosts_cached": len(self._ghosts),
            "trails_cached": len(self._trails),
            "panels_cached": len(self._panels),
            "streaks_count": len(self._streaks),
        }

    def _draw_streaks(self):
        for st in self._streaks:
            x = st["col"] * BG_STEP + 2
            trail = self.trail(
                st["color"], BG_STEP - 4, st["length"] * BG_STEP, alpha=70, segment=BG_STEP
            )
            self._screen.blit(trail, (x, st["y"] - trail.get_height()))
            head = self.block(st["color"], BG_STEP - 2).copy()
            head.set_alpha(85)
            self._screen.blit(head, (x - 1, st["y"]))

    # ------------------------------------------------------------------
    # Briques de base : blocs, traînées, panneaux
    # ------------------------------------------------------------------
    def block(self, color, size):
        key = (color, size)
        if key not in self._blocks:
            s = pygame.Surface((size, size), pygame.SRCALPHA)
            outer = pygame.Rect(1, 1, size - 2, size - 2)
            radius = max(2, size // 8)
            pygame.draw.rect(s, darken(color, 0.38), outer, border_radius=radius)
            inner = outer.inflate(-3, -3)
            inner.y -= 0
            pygame.draw.rect(s, color, inner, border_radius=radius)
            light = lighten(color, 0.5)
            pygame.draw.line(
                s, light, (inner.left + radius, inner.top), (inner.right - radius - 1, inner.top), 2
            )
            pygame.draw.line(
                s,
                light,
                (inner.left, inner.top + radius),
                (inner.left, inner.bottom - radius - 1),
                2,
            )
            gloss = pygame.Surface((max(1, inner.w - 6), max(1, inner.h // 2 - 2)), pygame.SRCALPHA)
            gloss.fill((255, 255, 255, 42))
            s.blit(gloss, (inner.x + 3, inner.y + 3))
            self._blocks[key] = s
        return self._blocks[key]

    def ghost(self, color):
        if color not in self._ghosts:
            s = pygame.Surface((S, S), pygame.SRCALPHA)
            r = pygame.Rect(2, 2, S - 4, S - 4)
            pygame.draw.rect(s, (*color, 34), r, border_radius=4)
            pygame.draw.rect(s, (*lighten(color, 0.25), 175), r, 2, border_radius=4)
            self._ghosts[color] = s
        return self._ghosts[color]

    def trail(self, color, width, height, alpha=150, segment=S):
        """Traînée lumineuse segmentée, plus intense en bas (près du bloc)."""
        height = max(1, int(height))
        key = (color, width, height, alpha, segment)
        if key not in self._trails:
            s = pygame.Surface((width, height), pygame.SRCALPHA)
            for y in range(height):
                t = (y + 1) / height
                a = alpha * (t**1.6)
                # petite coupure sombre entre chaque case, comme sur l'image
                if (height - y) % segment < 2:
                    a *= 0.35
                s.fill((*color, int(a)), (0, y, width, 1))
            self._trails[key] = s
            if len(self._trails) > 400:
                self._trails.pop(next(iter(self._trails)))
        return self._trails[key]

    def panel(self, rect, border=PANEL_BORDER, glow=None):
        rect = pygame.Rect(rect)
        key = (rect.w, rect.h, border, glow)
        if key not in self._panels:
            margin = 10 if glow else 0
            s = pygame.Surface((rect.w + margin * 2, rect.h + margin * 2), pygame.SRCALPHA)
            if glow:
                for i in range(margin, 0, -1):
                    pygame.draw.rect(
                        s,
                        (*glow, int(2.2 * (margin - i + 1))),
                        pygame.Rect(margin - i, margin - i, rect.w + i * 2, rect.h + i * 2),
                        border_radius=12 + i,
                    )
            body = pygame.Rect(margin, margin, rect.w, rect.h)
            pygame.draw.rect(s, PANEL_FILL, body, border_radius=12)
            pygame.draw.rect(s, (*border, 255), body, 2, border_radius=12)
            self._panels[key] = (s, margin)
        s, margin = self._panels[key]
        self._screen.blit(s, (rect.x - margin, rect.y - margin))

    def keycap(self, rect, content=None, icon=None, font_size=15):
        rect = pygame.Rect(rect)
        base = rect.move(0, 3)
        pygame.draw.rect(self._screen, (14, 22, 110), base, border_radius=7)
        pygame.draw.rect(self._screen, (52, 76, 205), rect, border_radius=7)
        pygame.draw.rect(self._screen, (130, 160, 255), rect, 1, border_radius=7)
        if icon:
            img = self._icons.get(icon, rect.h - 10, TEXT_COLOR)
            self._screen.blit(img, img.get_rect(center=rect.center))
        elif content:
            self.text(content, self.font("ui", font_size), TEXT_COLOR, rect.center, "center")

    # ------------------------------------------------------------------
    # Panneau gauche : titre, réserve, statistiques
    # ------------------------------------------------------------------
    def _title_surface(self, font, spacing):
        """Mot TETRIS d'une seule couleur, avec une ombre pleine discrète."""
        letters = [font.render(c, True, TITLE_COLOR) for c in "TETRIS"]
        shadows = [font.render(c, True, TITLE_SHADOW) for c in "TETRIS"]
        width = sum(i.get_width() + spacing for i in letters) - spacing + 4
        surf = pygame.Surface((width, letters[0].get_height() + 4), pygame.SRCALPHA)
        cursor = 0
        for light, dark in zip(letters, shadows, strict=True):
            surf.blit(dark, (cursor + 3, 3))
            surf.blit(light, (cursor, 0))
            cursor += light.get_width() + spacing
        return surf

    def _draw_title(self, x, y, width):
        size = 40
        while size > 16:
            surf = self._title_surface(self.font("title", size, True), 3)
            if surf.get_width() <= width:
                break
            size -= 1
        self._screen.blit(surf, (x, y))

    def _stat_card(self, rect, icon, label, value, color):
        self.panel(rect)
        icon_img = self._icons.get(icon, 30, color)
        self._screen.blit(icon_img, icon_img.get_rect(midleft=(rect.x + 16, rect.centery)))
        self.text(label, self.font("ui", 15), MUTED_COLOR, (rect.x + 58, rect.y + 9))
        font = self.fit_font("title", str(value), rect.w - 70, 22, bold=True)
        self.text(value, font, color, (rect.x + 58, rect.y + 28))

    @staticmethod
    def _format(number):
        return f"{number:,}".replace(",", " ")

    def _draw_left(self, game):
        sm = game.score_manager
        x, w = LEFT_X, PANEL_W
        self._draw_title(x, 34, w)

        # --- Réserve (HOLD) ---
        hold = pygame.Rect(x, 100, w, 124)
        self.panel(hold)
        self._screen.blit(self._icons.get("hold", 20, CYAN), (hold.x + 14, hold.y + 12))
        self.text("RÉSERVE", self.font("ui", 17), MUTED_COLOR, (hold.x + 42, hold.y + 11))
        self.keycap((hold.right - 40, hold.y + 9, 26, 24), "C")
        if game.hold_piece is not None:
            self._mini_piece(game.hold_piece, hold.centerx, hold.y + 78, 24, dim=not game.can_hold)
        else:
            self.text(
                "vide", self.font("text", 17), (70, 90, 170), (hold.centerx, hold.y + 78), "center"
            )

        # --- Statistiques ---
        self._stat_card(
            pygame.Rect(x, 240, w, 64), "trophy", "SCORE", self._format(sm.score), ACCENT_COLOR
        )
        self._stat_card(
            pygame.Rect(x, 312, w, 64),
            "star",
            "MEILLEUR",
            self._format(max(sm.best, sm.score)),
            COLORS["T"],
        )
        self._stat_card(
            pygame.Rect(x, 384, w, 64), "bolt", f"NIVEAU  •  {game.diff['name']}", sm.level, CYAN
        )
        self._stat_card(pygame.Rect(x, 456, w, 64), "lines", "LIGNES", sm.lines, COLORS["S"])

        combo = sm.combo if sm.combo > 0 else 0
        self._stat_card(
            pygame.Rect(x, 528, w, 64), "flame", "COMBO", f"x{combo}" if combo else "—", COLORS["L"]
        )

        # --- Progression du niveau + jauge de vitesse ---
        self.text("NIVEAU SUIVANT", self.font("ui", 14), MUTED_COLOR, (x + 2, 604))
        self.text(
            f"{sm.lines % sm.lines_per_level}/{sm.lines_per_level}",
            self.font("ui", 14),
            MUTED_COLOR,
            (x + w, 604),
            "topright",
        )
        self._bar(pygame.Rect(x, 624, w, 12), sm.level_progress, CYAN)

        mode = "EN HAUSSE" if game.diff["dynamic"] else "CONSTANTE"
        self.text(f"VITESSE  •  {mode}", self.font("ui", 14), MUTED_COLOR, (x + 2, 650))
        self.text(
            f"x{game.speed_multiplier():.1f}",
            self.font("title", 14, True),
            self._speed_color(game.speed_gauge()),
            (x + w, 649),
            "topright",
        )
        gauge = game.speed_gauge()
        self._bar(pygame.Rect(x, 672, w, 12), gauge, self._speed_color(gauge))

    @staticmethod
    def _speed_color(t):
        """Vert -> jaune -> rouge selon la vitesse."""
        green, yellow, red = COLORS["S"], COLORS["O"], COLORS["Z"]
        a, b, u = (green, yellow, t * 2) if t < 0.5 else (yellow, red, t * 2 - 1)
        return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))

    def _bar(self, bar, ratio, color):
        pygame.draw.rect(self.screen, (9, 13, 64), bar, border_radius=6)
        fill = bar.copy()
        fill.w = max(bar.h, int(bar.w * ratio))
        if ratio > 0.005 or color:
            pygame.draw.rect(self.screen, color, fill, border_radius=6)
            pygame.draw.rect(
                self.screen,
                lighten(color, 0.5),
                (fill.x + 4, fill.y + 2, max(0, fill.w - 8), 3),
                border_radius=2,
            )
        pygame.draw.rect(self.screen, PANEL_BORDER, bar, 2, border_radius=6)

    # ------------------------------------------------------------------
    # Panneau droit : suivantes + commandes
    # ------------------------------------------------------------------
    def _mini_piece(self, piece, cx, cy, size, dim=False):
        xs = [x for x, _ in piece.blocks]
        ys = [y for _, y in piece.blocks]
        w = (max(xs) - min(xs) + 1) * size
        h = (max(ys) - min(ys) + 1) * size
        left, top = cx - w // 2, cy - h // 2
        img = self.block(piece.color, size)
        if dim:
            img = img.copy()
            img.set_alpha(80)
        for x, y in piece.blocks:
            self._screen.blit(img, (left + (x - min(xs)) * size, top + (y - min(ys)) * size))

    def _draw_right(self, game):
        x, w = RIGHT_X, PANEL_W
        nxt = pygame.Rect(x, BOARD_Y, w, 322)
        self.panel(nxt)
        self._screen.blit(self._icons.get("next", 20, CYAN), (nxt.x + 14, nxt.y + 12))
        self.text("SUIVANTES", self.font("ui", 17), MUTED_COLOR, (nxt.x + 42, nxt.y + 11))
        slots = [(nxt.y + 92, 28), (nxt.y + 198, 20), (nxt.y + 262, 20)]
        for i, (cy, size) in enumerate(slots):
            if i < min(len(game.queue), game.diff["next"]):
                self._mini_piece(game.queue[i], nxt.centerx, cy, size, dim=i > 0)
            if i < 2:
                line_y = (cy + slots[i + 1][0]) // 2 + (6 if i == 0 else 0)
                pygame.draw.line(
                    self._screen, (26, 40, 130), (nxt.x + 18, line_y), (nxt.right - 18, line_y)
                )

        # --- Commandes ---
        ctl = pygame.Rect(x, BOARD_Y + 340, w, 340)
        self.panel(ctl)
        self.text("COMMANDES", self.font("ui", 17), MUTED_COLOR, (ctl.x + 16, ctl.y + 11))
        rows = [
            ([("arrow_left", None), ("arrow_right", None)], "Déplacer"),
            ([("arrow_up", None)], "Rotation"),
            ([("arrow_down", None)], "Chute douce"),
            ([(None, "ESPACE")], "Chute rapide"),
            ([(None, "C")], "Réserve"),
            ([(None, "P")], "Pause"),
            ([(None, "M")], "Son : coupé" if game.sounds.muted else "Son : activé"),
            ([(None, "R")], "Recommencer"),
        ]
        y = ctl.y + 46
        for keys, label in rows:
            kx = ctl.x + 16
            for icon, txt in keys:
                width = 64 if txt == "ESPACE" else 28
                self.keycap((kx, y, width, 26), txt, icon, font_size=13 if txt == "ESPACE" else 16)
                kx += width + 4
            self.text(
                label, self.font("text", 18, True), TEXT_COLOR, (ctl.x + 98, y + 13), "midleft"
            )
            y += 35

    # ------------------------------------------------------------------
    # Grille de jeu
    # ------------------------------------------------------------------
    def _build_empty_board(self):
        surf = pygame.Surface((BOARD_W, BOARD_H))
        surf.fill(GRID_GAP)
        for y in range(ROWS):
            for x in range(COLS):
                pygame.draw.rect(
                    surf, CELL_EMPTY, (x * S + 1, y * S + 1, S - 2, S - 2), border_radius=3
                )
        return surf

    def _draw_board(self, game):
        ox, oy = self._effects.shake_offset()
        bx, by = BOARD_X + ox, BOARD_Y + oy
        area = pygame.Rect(bx, by, BOARD_W, BOARD_H)

        heat = round(game.speed_gauge() * 8) / 8
        hot = (235, 5, 75)
        border = tuple(int(BOARD_BORDER[i] + (hot[i] - BOARD_BORDER[i]) * heat) for i in range(3))
        self.panel(area.inflate(8, 8), border, glow=border)
        self._screen.blit(self._empty_board, area)

        previous_clip = self._screen.get_clip()
        self._screen.set_clip(area)

        piece = game.current_piece
        playing = game.started and not game.game_over

        # blocs verrouillés
        for y, row in enumerate(game.board.grid):
            for x, color in enumerate(row):
                if color is not None:
                    self._screen.blit(self.block(color, S), (bx + x * S, by + y * S))

        # ombre (ghost) + pièce active
        if piece is not None and playing:
            drop = game.ghost_distance() if game.diff["ghost"] else 0
            if drop > 0:
                for x, y in piece.cells(0, drop):
                    if y >= 0:
                        self._screen.blit(self.ghost(piece.color), (bx + x * S, by + y * S))
            for x, y in piece.cells():
                if y >= 0:
                    self._screen.blit(self.block(piece.color, S), (bx + x * S, by + y * S))

        # flashs de lignes + particules
        for f in self._effects.flashes:
            a = int(230 * (1 - f["age"] / 0.3))
            flash = pygame.Surface((BOARD_W, S), pygame.SRCALPHA)
            flash.fill((255, 255, 255, a))
            self._screen.blit(flash, (bx, by + f["y"] * S))

        self._fx.fill((0, 0, 0, 0))
        for p in self._effects.particles:
            fade = 1 - p["age"] / p["life"]
            size = max(1, int(p["size"] * (0.4 + 0.6 * fade)))
            pygame.draw.rect(
                self._fx,
                (*lighten(p["color"], 0.3), int(255 * fade)),
                (p["x"], p["y"], size, size),
                border_radius=1,
            )
        self._screen.blit(self._fx, (bx, by))
        self._screen.set_clip(previous_clip)

        # bannières (SIMPLE / DOUBLE / TETRIS ! / NIVEAU)
        for i, b in enumerate(self._effects.banners):
            life = b["age"] / b["duration"]
            alpha = int(255 * min(1.0, (1 - life) * 3, life * 10 + 0.2))
            font = self.font("title", 26, True)
            img = self.glow_text(b["text"], font, b["color"], glow=4)
            img.set_alpha(max(0, alpha))
            self._screen.blit(
                img,
                img.get_rect(
                    center=(BOARD_X + BOARD_W // 2, BOARD_Y + 230 + i * 46 - b["age"] * 36)
                ),
            )

    # ------------------------------------------------------------------
    # Écrans superposés : menu, pause, fin de partie
    # ------------------------------------------------------------------
    def _dim(self, alpha=185):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((3, 5, 30, alpha))
        self._screen.blit(overlay, (0, 0))

    def _pulse(self):
        return int(150 + 105 * math.sin(self._time * 4))

    def _hint(self, content, y, size=22):
        img = self.font("ui", size).render(content, True, TEXT_COLOR)
        img.set_alpha(self._pulse())
        self._screen.blit(img, img.get_rect(center=(WIDTH // 2, y)))

    def _draw_menu(self, game):
        self._dim(190)
        cx = WIDTH // 2
        d = game.diff
        color = d["color"]

        # --- titre ---
        title = self._title_surface(self.font("title", 88, True), 8)
        self._screen.blit(title, title.get_rect(center=(cx, 150)))

        # --- sélecteur de difficulté ---
        self.text("CHOISIS TA DIFFICULTÉ", self.font("ui", 20), MUTED_COLOR, (cx, 262), "center")
        name = self.glow_text(d["name"], self.font("title", 46, True), color, 5)
        self._screen.blit(name, name.get_rect(center=(cx, 322)))
        pulse = int(3 * math.sin(self._time * 5))
        for sign, icon in ((-1, "arrow_left"), (1, "arrow_right")):
            self.keycap((cx + sign * 215 - 20 + pulse * sign * -1, 306, 40, 34), icon=icon)

        for i, item in enumerate(DIFFICULTIES):
            active = i == game.difficulty_index
            pygame.draw.circle(
                self._screen,
                item["color"] if active else (40, 56, 140),
                (cx - 36 + i * 24, 372),
                7 if active else 5,
            )

        self.text(d["desc"], self.font("ui", 20), TEXT_COLOR, (cx, 410), "center")

        # vitesse (barres) + multiplicateur de score
        speed = 1 + DIFFICULTIES.index(d)
        self.text("VITESSE", self.font("ui", 16), MUTED_COLOR, (cx - 130, 452), "midright")
        for i in range(4):
            pygame.draw.rect(
                self._screen,
                color if i < speed else (30, 44, 120),
                (cx - 118 + i * 22, 444, 18, 16),
                border_radius=4,
            )
        self.text(
            f"SCORE  x{d['mult']:g}", self.font("ui", 16), ACCENT_COLOR, (cx + 20, 452), "midleft"
        )
        mode = "Vitesse constante" if not d["dynamic"] else "Vitesse progressive"
        self.text(
            f"{mode}  •  niveau suivant tous les {d['lines']} lignes",
            self.font("text", 17),
            MUTED_COLOR,
            (cx, 484),
            "center",
        )

        star = self._icons.get("star", 20, COLORS["T"])
        best = self._format(game.bests.get(d["name"], 0))
        label = self.font("ui", 20, True).render(f"Meilleur : {best}", True, TEXT_COLOR)
        sx = cx - (star.get_width() + 8 + label.get_width()) // 2
        self._screen.blit(star, (sx, 506))
        self._screen.blit(label, (sx + star.get_width() + 8, 506))

        self._hint("APPUYEZ SUR ENTRÉE POUR JOUER", 575, 26)
        self.keycap((cx - 50, 605, 100, 30), "ENTRÉE", font_size=15)
        self.text("Échap pour quitter", self.font("text", 16), MUTED_COLOR, (cx, 672), "center")

    def _card(self, height, border):
        rect = pygame.Rect(0, 0, 400, height)
        rect.center = (BOARD_X + BOARD_W // 2, BOARD_Y + BOARD_H // 2)
        self.panel(rect, border, glow=border)
        return rect

    def _draw_pause(self):
        self._dim(150)
        card = self._card(230, CYAN)
        icon = self._icons.get("pause", 52, CYAN)
        self._screen.blit(icon, icon.get_rect(center=(card.centerx, card.y + 52)))
        title = self.glow_text("PAUSE", self.font("title", 40, True), CYAN, 4)
        self._screen.blit(title, title.get_rect(center=(card.centerx, card.y + 115)))
        self.text(
            "Appuyez sur P pour continuer",
            self.font("ui", 20),
            TEXT_COLOR,
            (card.centerx, card.y + 165),
            "center",
        )
        self.text(
            "R : recommencer   •   Entrée : menu",
            self.font("text", 16),
            MUTED_COLOR,
            (card.centerx, card.y + 195),
            "center",
        )

    def _draw_game_over(self, game):
        self._dim(185)
        red = COLORS["Z"]
        card = self._card(300, red)
        title = self.glow_text("GAME OVER", self.font("title", 36, True), red, 4)
        self._screen.blit(title, title.get_rect(center=(card.centerx, card.y + 50)))
        self.text("SCORE", self.font("ui", 18), MUTED_COLOR, (card.centerx, card.y + 105), "center")
        font = self.fit_font(
            "title", self._format(game.score_manager.score), card.w - 40, 38, bold=True
        )
        self.text(
            self._format(game.score_manager.score),
            font,
            ACCENT_COLOR,
            (card.centerx, card.y + 142),
            "center",
        )
        if game.new_record:
            star = self._icons.get("star", 24, ACCENT_COLOR)
            label = "NOUVEAU RECORD !"
            img = self.glow_text(label, self.font("ui", 22, True), ACCENT_COLOR, 2)
            total = star.get_width() + 8 + img.get_width()
            sx = card.centerx - total // 2
            self._screen.blit(star, (sx, card.y + 178))
            self._screen.blit(img, (sx + star.get_width() + 8 - 5, card.y + 173))
        else:
            self.text(
                f"Meilleur : {self._format(game.score_manager.best)}",
                self.font("ui", 20),
                MUTED_COLOR,
                (card.centerx, card.y + 192),
                "center",
            )
        self.keycap((card.x + 40, card.y + 238, 28, 28), "R")
        self.text(
            "rejouer", self.font("ui", 20), TEXT_COLOR, (card.x + 78, card.y + 252), "midleft"
        )
        self.keycap((card.centerx + 20, card.y + 238, 76, 28), "ENTRÉE", font_size=14)
        self.text(
            "menu", self.font("ui", 20), TEXT_COLOR, (card.centerx + 104, card.y + 252), "midleft"
        )

    # ------------------------------------------------------------------
    def draw(self, game):
        self._screen.blit(self._background, (0, 0))
        self._draw_streaks()
        self._draw_left(game)
        self._draw_right(game)
        self._draw_board(game)

        if not game.started:
            self._draw_menu(game)
        elif game.paused:
            self._draw_pause()
        elif game.game_over:
            self._draw_game_over(game)

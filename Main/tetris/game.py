import math

import pygame

from .board import Board
from .effects import Effects
from .piece import Piece, PieceBag
from .renderer import Renderer
from .score_manager import ScoreManager
from .settings import (
    CELL_SIZE,
    CYAN,
    DAS_DELAY,
    DAS_INTERVAL,
    DEFAULT_DIFFICULTY,
    DIFFICULTIES,
    FASTEST_MS,
    FPS,
    HEIGHT,
    REFERENCE_MS,
    SLOWEST_MS,
    SOFT_DROP_INTERVAL,
    WIDTH,
)
from .sounds import SoundManager


class Game:
    """Coordonne les objets et contrôle la boucle principale du jeu."""

    QUEUE_SIZE = 3

    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Tetris - Néon")
        self._screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self._clock = pygame.time.Clock()

        self._sounds = SoundManager()
        self._effects = Effects(CELL_SIZE)
        self._renderer = Renderer(self._screen, self._effects)
        self._bests = ScoreManager.load_all()
        self._difficulty_index = DEFAULT_DIFFICULTY
        self._started = False
        self.reset()

    @property
    def screen(self):
        """Retourne l'écran Pygame."""
        return self._screen

    @property
    def clock(self):
        """Retourne l'horloge Pygame."""
        return self._clock

    @property
    def sounds(self):
        """Retourne le gestionnaire de sons."""
        return self._sounds

    @property
    def effects(self):
        """Retourne l'objet Effects."""
        return self._effects

    @property
    def renderer(self):
        """Retourne l'objet Renderer."""
        return self._renderer

    @property
    def bests(self):
        """Retourne les meilleurs scores (lecture seule)."""
        return self._bests.copy()

    @property
    def difficulty_index(self):
        """Retourne l'index de difficulté."""
        return self._difficulty_index

    @property
    def started(self):
        """Retourne si le jeu a commencé."""
        return self._started

    @property
    def board(self):
        """Retourne le plateau de jeu."""
        return self._board

    @property
    def score_manager(self):
        """Retourne le gestionnaire de score."""
        return self._score_manager

    @property
    def bag(self):
        """Retourne le sac de pièces."""
        return self._bag

    @property
    def current_piece(self):
        """Retourne la pièce actuelle."""
        return self._current_piece

    @property
    def queue(self):
        """Retourne la file de pièces (lecture seule)."""
        return self._queue[:]

    @property
    def hold_piece(self):
        """Retourne la pièce en réserve."""
        return self._hold_piece

    @property
    def can_hold(self):
        """Retourne si la réserve est disponible."""
        return self._can_hold

    @property
    def paused(self):
        """Retourne si le jeu est en pause."""
        return self._paused

    @property
    def new_record(self):
        """Retourne si un nouveau record a été établi."""
        return self._new_record

    @property
    def game_over(self):
        """Retourne si le jeu est terminé."""
        return self._game_over

    @property
    def fall_timer(self):
        """Retourne le timer de chute."""
        return self._fall_timer

    @property
    def play_time(self):
        """Retourne le temps de jeu."""
        return self._play_time

    @property
    def current_interval(self):
        """Retourne l'intervalle de chute actuel."""
        return self._current_interval

    @property
    def move_dir(self):
        """Retourne la direction de mouvement."""
        return self._move_dir

    @property
    def move_timer(self):
        """Retourne le timer de mouvement."""
        return self._move_timer

    @property
    def move_delayed(self):
        """Retourne si le mouvement est retardé."""
        return self._move_delayed

    @property
    def soft_timer(self):
        """Retourne le timer de chute douce."""
        return self._soft_timer

    # ------------------------------------------------------------------
    @property
    def diff(self):
        return DIFFICULTIES[self.difficulty_index]

    def target_interval(self):
        """Intervalle de chute visé (ms), selon la difficulté et la progression.

        Facile / Normal : constant.
        Difficile / Expert : décroissance exponentielle continue en fonction
        du score ET du temps de jeu, bornée par la limite "min".
        """
        d = self.diff
        if not d["dynamic"]:
            return float(d["base"])
        progress = self._score_manager.score / d["score_ref"] + self._play_time / d["time_ref"]
        value = d["min"] + (d["base"] - d["min"]) * math.exp(-progress)
        return max(float(d["min"]), value)

    def fall_interval(self):
        return self._current_interval

    def update_speed(self, dt):
        """Rapproche en douceur la vitesse réelle de la vitesse visée.

        Les gros gains de score (lignes, chutes) ne provoquent donc jamais
        de saut brutal, et la vitesse ne peut que monter (jamais redescendre).
        """
        target = self.target_interval()
        if target < self._current_interval:
            self._current_interval += (target - self._current_interval) * min(1.0, dt * 2.0)

    def speed_multiplier(self):
        """Vitesse affichée : x1.0 = vitesse du mode Normal."""
        return REFERENCE_MS / self._current_interval

    def speed_gauge(self):
        """Jauge 0..1 (échelle logarithmique) de la vitesse actuelle."""
        value = math.log(SLOWEST_MS / self._current_interval)
        return max(0.0, min(1.0, value / math.log(SLOWEST_MS / FASTEST_MS)))

    def change_difficulty(self, step):
        self._difficulty_index = (self._difficulty_index + step) % len(DIFFICULTIES)
        self._sounds.play("move")
        self.reset()

    def reset(self):
        self._board = Board()
        d = self.diff
        self._score_manager = ScoreManager(self._bests.get(d["name"], 0), d["lines"], d["mult"])
        self._bag = PieceBag()
        self._current_piece = self._bag.draw()
        self._queue = [self._bag.draw() for _ in range(self.QUEUE_SIZE)]
        self._hold_piece = None
        self._can_hold = True
        self._paused = False
        self._new_record = False
        self._game_over = not self._board.is_valid(self._current_piece)
        self._fall_timer = 0
        self._play_time = 0.0
        self._current_interval = float(d["base"])
        self._move_dir = 0
        self._move_timer = 0
        self._move_delayed = True
        self._soft_timer = 0
        self._effects.reset()

    def end_game(self):
        self._game_over = True
        self._sounds.play("gameover")
        if self._score_manager.is_record():
            self._new_record = True
            self._bests[self.diff["name"]] = self._score_manager.score
            self._score_manager.best = self._score_manager.score
            ScoreManager.save_all(self._bests)

    # ------------------------------------------------------------------
    def spawn_next_piece(self):
        self._current_piece = self._queue.pop(0)
        self._queue.append(self._bag.draw())
        self._can_hold = True
        self._fall_timer = 0

        if not self._board.is_valid(self._current_piece):
            self.end_game()

    def move_piece(self, dx, dy):
        if self._board.is_valid(self._current_piece, dx, dy):
            self._current_piece.move(dx, dy)
            if dx:
                self._sounds.play("move")
            return True
        return False

    def rotate_piece(self):
        rotated = self._current_piece.rotated_blocks()
        # Petits décalages ("wall kicks") pour pouvoir tourner contre un mur.
        for dx in (0, -1, 1, -2, 2):
            if self._board.is_valid(self._current_piece, dx, 0, rotated):
                self._current_piece.rotate()
                self._current_piece.move(dx, 0)
                self._sounds.play("rotate")
                return

    def hold(self):
        if not self._can_hold:
            return
        shape = self._current_piece.shape
        if self._hold_piece is None:
            self._hold_piece = Piece(shape)
            self._current_piece = self._queue.pop(0)
            self._queue.append(self._bag.draw())
        else:
            self._current_piece = Piece(self._hold_piece.shape)
            self._hold_piece = Piece(shape)
        self._can_hold = False
        self._fall_timer = 0
        self._sounds.play("hold")
        if not self._board.is_valid(self._current_piece):
            self.end_game()

    def ghost_distance(self):
        distance = 0
        while self._board.is_valid(self._current_piece, 0, distance + 1):
            distance += 1
        return distance

    def lock_and_continue(self, hard=False):
        if not self._board.lock_piece(self._current_piece):
            self.end_game()
            return

        removed = self._board.clear_lines()
        old_level = self._score_manager.level
        self._score_manager.add_lines(removed)
        if removed:
            self._effects.line_clear(self._board.last_cleared, removed)
            self._sounds.play(f"clear{min(removed, 4)}")
        else:
            self._sounds.play("drop" if hard else "land")
        if self._score_manager.level > old_level:
            self._sounds.play("level")
            self._effects.add_banner(f"NIVEAU {self._score_manager.level}", CYAN, 1.8)
            if self.diff["dynamic"]:
                self._effects.add_banner("PLUS RAPIDE !", self.diff["color"], 1.8)
        self.spawn_next_piece()

    def hard_drop(self):
        cells = self._current_piece.cells()
        distance = 0
        while self.move_piece(0, 1):
            distance += 1
        self._effects.hard_drop(cells, distance, self._current_piece.color)  # secousse seulement
        self._score_manager.add_hard_drop(distance)
        self.lock_and_continue(hard=True)

    # ------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if event.key == pygame.K_m:
                    self._sounds.toggle()
                    continue

                if not self._started:
                    if event.key == pygame.K_LEFT:
                        self.change_difficulty(-1)
                    elif event.key == pygame.K_RIGHT:
                        self.change_difficulty(1)
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        self._started = True
                        self.reset()
                        self._sounds.play("start")
                    continue

                if event.key == pygame.K_r:
                    self.reset()
                    continue

                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and (
                    self._paused or self._game_over
                ):
                    self._started = False  # retour au menu de difficulté
                    self.reset()
                    continue

                if event.key == pygame.K_p and not self._game_over:
                    self._paused = not self._paused
                    continue

                if self._paused or self._game_over:
                    continue

                if event.key == pygame.K_LEFT:
                    self.start_move(-1)
                elif event.key == pygame.K_RIGHT:
                    self.start_move(1)
                elif event.key == pygame.K_DOWN:
                    self._soft_timer = -DAS_DELAY
                    if self.move_piece(0, 1):
                        self._score_manager.add_soft_drop()
                    else:
                        self.lock_and_continue()
                elif event.key == pygame.K_UP:
                    self.rotate_piece()
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()
                elif event.key in (pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    self.hold()

        return True

    def start_move(self, direction):
        self.move_piece(direction, 0)
        self._move_dir = direction
        self._move_timer = 0
        self._move_delayed = True

    def handle_held_keys(self, delta_ms):
        """Répétition automatique des touches maintenues."""
        keys = pygame.key.get_pressed()

        if self._move_dir:
            held = keys[pygame.K_LEFT if self._move_dir < 0 else pygame.K_RIGHT]
            if not held:
                self._move_dir = 0
            else:
                self._move_timer += delta_ms
                limit = DAS_DELAY if self._move_delayed else DAS_INTERVAL
                while self._move_timer >= limit and not self._game_over:
                    self._move_timer -= limit
                    self._move_delayed = False
                    limit = DAS_INTERVAL
                    self.move_piece(self._move_dir, 0)

        if keys[pygame.K_DOWN]:
            self._soft_timer += delta_ms
            while self._soft_timer >= SOFT_DROP_INTERVAL:
                self._soft_timer -= SOFT_DROP_INTERVAL
                if self.move_piece(0, 1):
                    self._score_manager.add_soft_drop()

    def update(self, delta_ms):
        dt = delta_ms / 1000
        self._renderer.update(dt)
        self._effects.update(dt)

        if not self._started or self._paused or self._game_over:
            return

        self.handle_held_keys(delta_ms)

        self._play_time += dt
        self.update_speed(dt)

        self._fall_timer += delta_ms
        interval = self.fall_interval()
        while self._fall_timer >= interval and not self._game_over:
            self._fall_timer -= interval
            if not self.move_piece(0, 1):
                self.lock_and_continue()
                break

    def run(self):
        running = True
        while running:
            delta_ms = min(self._clock.tick(FPS), 50)
            running = self.handle_events()
            self.update(delta_ms)

            self._renderer.draw(self)
            pygame.display.flip()

        pygame.quit()

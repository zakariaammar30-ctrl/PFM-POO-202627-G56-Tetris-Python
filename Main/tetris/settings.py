# Constantes du jeu Tetris
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, "assets", "fonts")
SAVE_FILE = os.path.join(BASE_DIR, "highscore.json")

# --- Grille -----------------------------------------------------------
COLS = 10
ROWS = 20
CELL_SIZE = 34

# --- Fenêtre ----------------------------------------------------------
WIDTH = 880
HEIGHT = 740
FPS = 60

BOARD_X = 270
BOARD_Y = 30
BOARD_W = COLS * CELL_SIZE
BOARD_H = ROWS * CELL_SIZE

LEFT_X = 30
RIGHT_X = BOARD_X + BOARD_W + 25
PANEL_W = 215

# --- Contrôles (délais en millisecondes) --------------------------------
DAS_DELAY = 150  # délai avant répétition gauche/droite
DAS_INTERVAL = 45  # vitesse de répétition gauche/droite
SOFT_DROP_INTERVAL = 40  # vitesse de la chute douce

# --- Palette "néon sur marine", inspirée de l'image de référence ----------
BG_TOP = (3, 5, 34)
BG_BOTTOM = (8, 12, 70)
BG_CELL = (10, 15, 76)
CELL_EMPTY = (9, 13, 64)
GRID_GAP = (3, 5, 36)

PANEL_FILL = (6, 9, 50, 222)
PANEL_BORDER = (36, 56, 170)
BOARD_BORDER = (40, 110, 255)

TEXT_COLOR = (236, 241, 255)
MUTED_COLOR = (122, 142, 224)
ACCENT_COLOR = (255, 215, 30)
CYAN = (30, 200, 255)

COLORS = {
    "I": (30, 200, 255),  # cyan
    "O": (255, 215, 30),  # jaune
    "T": (170, 50, 240),  # violet
    "S": (60, 200, 45),  # vert
    "Z": (235, 5, 75),  # rouge
    "J": (20, 110, 255),  # bleu
    "L": (255, 135, 0),  # orange
}

# Couleur unique du titre (même cyan que les icônes et la bordure)
TITLE_COLOR = CYAN
TITLE_SHADOW = (4, 10, 70)

# --- Difficultés ---------------------------------------------------------
# base    : intervalle de chute de départ en ms (plus petit = plus rapide)
# dynamic : False -> vitesse CONSTANTE ; True -> accélération continue
# min     : limite de vitesse (intervalle plancher en ms, jamais dépassée)
# score_ref / time_ref : rythme de l'accélération. La progression vaut
#     p = score / score_ref + secondes_jouées / time_ref
#   et l'intervalle suit  min + (base - min) * exp(-p)
#   -> courbe lisse, qui ne remonte jamais. Plus les valeurs sont petites,
#      plus le jeu accélère vite.
# lines : lignes pour monter d'un niveau (le niveau sert au score)
# mult  : multiplicateur de score
# next  : pièces suivantes visibles, ghost : ombre de la pièce
DIFFICULTIES = [
    {
        "name": "FACILE",
        "color": COLORS["S"],
        "base": 1000,
        "dynamic": False,
        "lines": 12,
        "mult": 1.0,
        "next": 3,
        "ghost": True,
        "desc": "Vitesse lente et constante  •  3 suivantes  •  ombre",
    },
    {
        "name": "NORMAL",
        "color": COLORS["I"],
        "base": 800,
        "dynamic": False,
        "lines": 10,
        "mult": 1.5,
        "next": 3,
        "ghost": True,
        "desc": "Vitesse standard et constante  •  3 suivantes  •  ombre",
    },
    {
        "name": "DIFFICILE",
        "color": COLORS["L"],
        "base": 700,
        "dynamic": True,
        "min": 100,
        "score_ref": 8000,
        "time_ref": 480,
        "lines": 8,
        "mult": 2.0,
        "next": 2,
        "ghost": True,
        "desc": "Accélération progressive  •  2 suivantes  •  ombre",
    },
    {
        "name": "EXPERT",
        "color": COLORS["Z"],
        "base": 450,
        "dynamic": True,
        "min": 50,
        "score_ref": 3500,
        "time_ref": 180,
        "lines": 6,
        "mult": 3.0,
        "next": 1,
        "ghost": False,
        "desc": "Accélération extrême  •  1 suivante  •  sans ombre",
    },
]
DEFAULT_DIFFICULTY = 1

# Échelle de la jauge de vitesse (ms) : la plus lente / la plus rapide possible
SLOWEST_MS = 1000
FASTEST_MS = min(d.get("min", d["base"]) for d in DIFFICULTIES)
REFERENCE_MS = 800  # vitesse "x1.0" = difficulté Normal

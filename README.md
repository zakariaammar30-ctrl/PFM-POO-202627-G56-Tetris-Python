# Tetris Néon

![Python](https://img.shields.io/badge/python-3.10%2B-blue)

A neon-styled Tetris written in Python with Pygame, built as an object-oriented programming project.

| Menu | Gameplay |
|---|---|
| ![Menu](Rapports/images/menu.png) | ![Gameplay](Rapports/images/gameplay.png) |

## Features

- Four difficulty levels, with progressive acceleration on the two hardest
- Ghost piece, hold, next-piece preview and fair 7-bag randomiser
- Particles, line flashes, screen shake and banners
- Sound effects synthesised in code
- One saved high score per difficulty

## Getting started

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
cd Main
pip install -r requirements.txt
python main.py
```

On Windows, activate with `.venv\Scripts\activate`.

## Controls

| Key | Action |
|---|---|
| ← → | Choose difficulty (menu) / move piece |
| Enter or Space | Start the game (menu) |
| ↑ | Rotate |
| ↓ | Soft drop |
| Space | Hard drop |
| C or Shift | Hold |
| P | Pause |
| Enter | Back to menu (pause or game over) |
| R | Restart |
| M | Mute |
| Esc | Quit |

## Difficulties

| Mode | Speed | Start delay | Fastest | Lines per level | Score | Next pieces | Ghost |
|---|---|---|---|---|---|---|---|
| Facile (easy) | constant | 1000 ms | - | 12 | x1 | 3 | yes |
| Normal | constant | 800 ms | - | 10 | x1.5 | 3 | yes |
| Difficile (hard) | progressive | 700 ms | 100 ms | 8 | x2 | 2 | yes |
| Expert | progressive | 450 ms | 50 ms | 6 | x3 | 1 | no |

## Project structure

```
Main/        game code (tetris/), tests and requirements
Rapports/    reports, UML diagrams and screenshots
```

## Object-oriented design

- **Encapsulation:** state is kept in protected attributes and exposed through properties.
- **Abstraction:** `GameComponent` is an abstract class that requires `update()` and `reset()`.
- **Inheritance:** `Effects` and `Renderer` extend `GameComponent`.
- **Polymorphism:** each subclass provides its own `update()`, `reset()` and `get_info()`.

## Development

```bash
cd Main
pip install -r requirements-dev.txt
ruff check .
pytest
```

## Team (group G56)

- Oussama Boutaounte
- Zakaria Elkamili

## License

See [LICENSE](LICENSE). Orbitron, Rajdhani and Press Start 2P are distributed under the SIL Open Font License (see `Main/tetris/assets/fonts`).

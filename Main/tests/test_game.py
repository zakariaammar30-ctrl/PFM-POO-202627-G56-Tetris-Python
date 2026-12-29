import pytest

from tetris.game import Game
from tetris.game_component import GameComponent


def test_base_component_is_abstract():
    with pytest.raises(TypeError):
        GameComponent()


def test_game_starts_and_draws_a_frame():
    game = Game()
    game.update(16)
    game.renderer.draw(game)
    assert isinstance(game.renderer, GameComponent)
    assert isinstance(game.effects, GameComponent)

from tetris.score_manager import ScoreManager


def test_line_score_uses_multiplier_and_combo():
    manager = ScoreManager(multiplier=2.0)
    manager.add_lines(1)
    assert manager.score == 200
    manager.add_lines(1)
    assert manager.score == 500


def test_level_goes_up():
    manager = ScoreManager(lines_per_level=4)
    manager.add_lines(4)
    assert manager.level == 2

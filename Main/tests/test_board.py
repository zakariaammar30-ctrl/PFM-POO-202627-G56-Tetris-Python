from tetris.board import Board
from tetris.piece import Piece
from tetris.settings import COLS, ROWS


def test_piece_cannot_leave_the_board():
    board = Board()
    piece = Piece("O")
    assert board.is_valid(piece)
    assert not board.is_valid(piece, dx=-COLS)
    assert not board.is_valid(piece, dy=ROWS)


def test_full_line_is_cleared():
    board = Board()
    for shape, column in (("I", 0), ("I", 4), ("O", 8)):
        piece = Piece(shape)
        offset = min(x for x, _ in piece.cells())
        piece.move(column - offset, ROWS - 2)
        assert board.lock_piece(piece)
    assert board.clear_lines() == 1
    assert len(board.grid) == ROWS

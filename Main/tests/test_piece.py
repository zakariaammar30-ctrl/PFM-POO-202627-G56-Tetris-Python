from tetris.piece import SHAPES, Piece, PieceBag


def test_bag_gives_each_shape_once_per_cycle():
    bag = PieceBag()
    assert sorted(bag.draw().shape for _ in range(7)) == sorted(SHAPES)


def normalized(blocks):
    min_x = min(x for x, _ in blocks)
    min_y = min(y for _, y in blocks)
    return sorted((x - min_x, y - min_y) for x, y in blocks)


def test_four_rotations_restore_the_shape():
    for shape in SHAPES:
        piece = Piece(shape)
        start = normalized(piece.blocks)
        for _ in range(4):
            piece.rotate()
        assert normalized(piece.blocks) == start

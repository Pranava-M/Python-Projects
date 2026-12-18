import copy
import random
from types import SimpleNamespace

import pytest

from conftest import load

game = load("2048 game/2048-game-main/2024game.py", "game2048")


def reference_move(board, direction):
    """Classic 2048 rules, written independently: slide toward the wall, each tile merges at most once."""
    def line_move(line):
        tiles = [v for v in line if v]
        out, points, i = [], 0, 0
        while i < len(tiles):
            if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
                out.append(tiles[i] * 2); points += tiles[i] * 2; i += 2
            else:
                out.append(tiles[i]); i += 1
        return out + [0] * (4 - len(out)), points

    b = [row[:] for row in board]
    total = 0
    for k in range(4):
        cells = {"Left": [(k, j) for j in range(4)], "Right": [(k, 3 - j) for j in range(4)],
                 "Up": [(j, k) for j in range(4)], "Down": [(3 - j, k) for j in range(4)]}[direction]
        new, points = line_move([board[r][c] for r, c in cells])
        total += points
        for (r, c), v in zip(cells, new):
            b[r][c] = v
    return b, total


@pytest.mark.parametrize("line, expected", [
    ([2, 2, 2, 2], ([4, 4, 0, 0], 8)),
    ([2, 2, 4, 0], ([4, 4, 0, 0], 4)),       # a merged tile does not merge again
    ([4, 0, 0, 4], ([8, 0, 0, 0], 8)),
    ([2, 4, 8, 16], ([2, 4, 8, 16], 0)),
])
def test_slide_line(line, expected):
    assert game.slide_line(line) == expected


def test_every_direction_matches_the_classic_rules():
    rng = random.Random(42)
    for _ in range(4000):
        board = [[rng.choice([0, 0, 0, 2, 2, 4, 8, 16]) for _ in range(4)] for _ in range(4)]
        for direction in ("Up", "Down", "Left", "Right"):
            assert game.move_board(board, direction) == reference_move(board, direction), (board, direction)


@pytest.fixture()
def app():
    a = game.Play_2048()
    a.withdraw()
    yield a
    a.destroy()


def test_a_move_adds_one_tile_and_a_blocked_move_adds_none(app):
    app.game_board = [[2, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    app.moves(SimpleNamespace(keysym="Left"))           # nothing can move left
    assert sum(v != 0 for row in app.game_board for v in row) == 1
    app.moves(SimpleNamespace(keysym="Right"))
    assert app.game_board[0][3] == 2
    assert sum(v != 0 for row in app.game_board for v in row) == 2


def test_score_and_tiles_beyond_2048(app):
    app.game_board = [[2048, 2048, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    app.score = 0
    app.moves(SimpleNamespace(keysym="Left"))           # makes a 4096 tile, which must still draw
    assert app.game_board[0][0] == 4096 and app.score == 4096
    app.show_board()

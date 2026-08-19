from src.sudoku import EMPTY, SudokuSolver


def test_sudoku_solves_rectangular_board():
    solution = [
        [1, 2, 3],
        [3, 1, 2],
    ]
    board = [
        [1, EMPTY, 3],
        [EMPTY, 1, EMPTY],
    ]
    regions = [
        ["top", "top", "top"],
        ["bottom", "bottom", "bottom"],
    ]

    assert SudokuSolver(board, regions).solve() == solution


def test_sudoku_solves_six_by_six_grid():
    solution = [
        [1, 2, 3, 4, 5, 6],
        [4, 5, 6, 1, 2, 3],
        [2, 3, 4, 5, 6, 1],
        [5, 6, 1, 2, 3, 4],
        [3, 4, 5, 6, 1, 2],
        [6, 1, 2, 3, 4, 5],
    ]
    board = [row[:] for row in solution]
    board[0][0] = EMPTY
    board[5][5] = EMPTY
    regions = [
        ["a", "a", "a", "b", "b", "b"],
        ["a", "a", "a", "b", "b", "b"],
        ["c", "c", "c", "d", "d", "d"],
        ["c", "c", "c", "d", "d", "d"],
        ["e", "e", "e", "f", "f", "f"],
        ["e", "e", "e", "f", "f", "f"],
    ]

    assert SudokuSolver(board, regions).solve() == solution


def test_sudoku_rejects_conflicting_givens():
    board = [
        [1, 1, 3],
        [3, 1, 2],
    ]
    regions = [
        ["top", "top", "top"],
        ["bottom", "bottom", "bottom"],
    ]

    assert SudokuSolver(board, regions).solve() is None

from src.tango import TangoSolver, SUN, MOON, UNKNOWN
from src.queens import EMPTY, MARK, QueensSolver


def test_basic_tango_solution():
    puzzle = [
        [SUN, UNKNOWN, MOON, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [MOON, UNKNOWN, UNKNOWN, SUN],
    ]

    solution = TangoSolver(puzzle).solve()

    assert solution is not None
    assert all(UNKNOWN not in row for row in solution)


def test_relationship_constraints():
    puzzle = [
        [SUN, UNKNOWN, MOON, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [MOON, UNKNOWN, UNKNOWN, SUN],
    ]

    horizontal = [
        ["", "=", "x"],
        ["", "", ""],
        ["", "", ""],
        ["x", "", ""],
    ]

    solution = TangoSolver(puzzle, horizontal=horizontal).solve()

    assert solution is not None

    for r in range(4):
        for c in range(3):
            rel = horizontal[r][c]
            if rel == "=":
                assert solution[r][c] == solution[r][c + 1]
            elif rel == "x":
                assert solution[r][c] != solution[r][c + 1]


def test_invalid_board_returns_none():
    puzzle = [
        [SUN, SUN, SUN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
    ]

    assert TangoSolver(puzzle).solve() is None


def test_rectangular_board_solution():
    puzzle = [
        [SUN, UNKNOWN, SUN, MOON],
        [MOON, SUN, MOON, UNKNOWN],
    ]

    solution = TangoSolver(puzzle).solve()

    assert solution == [
        [SUN, MOON, SUN, MOON],
        [MOON, SUN, MOON, SUN],
    ]


def test_queens_solution():
    regions = [
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
    ]
    board = [[EMPTY] * 4 for _ in range(4)]

    solution = QueensSolver(board, regions).solve()

    assert solution is not None
    assert all(sum(row) == 1 for row in solution)
    assert all(sum(solution[row][column] for row in range(4)) == 1 for column in range(4))


def test_queens_allows_non_adjacent_diagonal_conflict():
    assert QueensSolver._can_place(2, 2, "b", [(0, 0)], {0}, {"a"})


def test_queens_ignores_existing_cross_marks():
    regions = [
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
        ["a", "b", "c", "d"],
    ]
    board = [[EMPTY] * 4 for _ in range(4)]
    board[0][3] = MARK

    solution = QueensSolver(board, regions).solve()

    assert solution is not None

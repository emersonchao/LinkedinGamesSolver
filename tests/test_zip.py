from src.zip import ZipSolver


def test_zip_fills_every_cell_in_order():
    numbers = [
        [1, 0, 0, 0],
        [0, 0, 0, 2],
    ]

    path = ZipSolver(numbers, 2, 4).solve()

    assert path is not None
    assert len(path) == 8
    assert path[0] == (0, 0)
    assert len(set(path)) == 8
    assert path.index((1, 3)) > path.index((0, 0))


def test_zip_rejects_missing_number_one():
    numbers = [
        [0, 2],
        [0, 0],
    ]

    try:
        ZipSolver(numbers, 2, 2)
    except ValueError as error:
        assert "number 1" in str(error)
    else:
        raise AssertionError("ZipSolver accepted a board without number 1")


def test_zip_rejects_duplicate_numbers():
    numbers = [
        [1, 0],
        [0, 1],
    ]

    try:
        ZipSolver(numbers, 2, 2)
    except ValueError as error:
        assert "duplicate" in str(error)
    else:
        raise AssertionError("ZipSolver accepted duplicate numbers")


def test_zip_honors_blocked_edges():
    numbers = [
        [1, 0, 0],
        [0, 0, 2],
    ]
    blocked_edges = {
        frozenset({(0, 0), (1, 0)}),
    }

    path = ZipSolver(numbers, 2, 3, blocked_edges).solve()

    assert path is not None
    assert path[0] == (0, 0)
    assert path[1] == (0, 1)

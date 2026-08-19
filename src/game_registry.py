from dataclasses import dataclass
from typing import Awaitable, Callable, Optional

from playwright.async_api import Page

from .linkedin_adapter import LinkedInTangoAdapter
from .linkedin_queens_adapter import LinkedInQueensAdapter
from .linkedin_sudoku_adapter import LinkedInSudokuAdapter
from .linkedin_zip_adapter import LinkedInZipAdapter
from .queens import QueensSolver
from .sudoku import SudokuSolver
from .zip import ZipSolver
from .tango import TangoSolver, pretty

SolverFlow = Callable[[Page], Awaitable[None]]


@dataclass(frozen=True)
class GameSpec:
    name: str
    slug: str
    container_test_id: Optional[str]
    solve: Optional[SolverFlow] = None


async def solve_tango(page: Page):
    adapter = LinkedInTangoAdapter(page)
    board = await adapter.read_board()
    horizontal, vertical = await adapter.read_relationships()
    solution = TangoSolver(board, horizontal=horizontal, vertical=vertical).solve()
    if solution is None:
        raise RuntimeError("The Tango board has no valid solution")

    print("Initial board:")
    print(pretty(board))
    print("Solution:")
    print(pretty(solution))
    await adapter.fill_solution(solution)


async def solve_queens(page: Page):
    adapter = LinkedInQueensAdapter(page)
    board, regions = await adapter.read_board()
    solution = QueensSolver(board, regions).solve()
    if solution is None:
        raise RuntimeError("The Queens board has no valid solution")
    print("Queens solution:")
    for row in solution:
        print(" ".join("Q" if value else "." for value in row))
    await adapter.fill_solution(solution)


async def solve_mini_sudoku(page: Page):
    adapter = LinkedInSudokuAdapter(page)
    board, regions = await adapter.read_board()
    solution = SudokuSolver(board, regions).solve()
    if solution is None:
        raise RuntimeError("The Mini Sudoku board has no valid solution")
    print("Mini Sudoku solution:")
    for row in solution:
        print(" ".join(str(value) for value in row))
    await adapter.fill_solution(solution)


async def solve_zip(page: Page):
    adapter = LinkedInZipAdapter(page)
    board, coordinate_grid, blocked_edges = await adapter.read_board()
    solution = ZipSolver(
        board, len(board), len(board[0]), blocked_edges=blocked_edges
    ).solve()
    if solution is None:
        raise RuntimeError("The Zip board has no valid solution")
    print("Zip path:")
    print(" ".join(f"({row}, {column})" for row, column in solution))
    await adapter.fill_solution(solution, coordinate_grid)


GAMES = {
    "tango": GameSpec("Tango", "tango", "tango-game-container", solve_tango),
    "queens": GameSpec("Queens", "queens", None, solve_queens),
    "mini-sudoku": GameSpec("Mini Sudoku", "mini-sudoku", None, solve_mini_sudoku),
    "zip": GameSpec("Zip", "zip", None, solve_zip),
}


def get_game(name: str) -> GameSpec:
    try:
        return GAMES[name.lower()]
    except KeyError as exc:
        available = ", ".join(sorted(GAMES))
        raise ValueError(f"Unknown game {name!r}; available games: {available}") from exc

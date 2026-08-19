from copy import deepcopy


EMPTY = 0


class SudokuSolver:
    def __init__(self, board, regions):
        self.board = deepcopy(board)
        self.rows = len(board)
        self.columns = len(board[0]) if board else 0
        if self.rows == 0 or self.columns == 0:
            raise ValueError("board must be non-empty")
        if any(len(row) != self.columns for row in board):
            raise ValueError("board must be rectangular")
        if len(regions) != self.rows or any(
            len(row) != self.columns for row in regions
        ):
            raise ValueError("regions must match board dimensions")
        self.regions = regions
        self.values = set(range(1, self.columns + 1))
        self.region_cells = {}
        for row in range(self.rows):
            for column in range(self.columns):
                self.region_cells.setdefault(regions[row][column], []).append(
                    (row, column)
                )

    def solve(self):
        board = deepcopy(self.board)
        if not self._valid_givens(board):
            return None
        if self._search(board):
            return board
        return None

    def _valid_givens(self, board):
        for row in range(self.rows):
            for column in range(self.columns):
                value = board[row][column]
                if value == EMPTY:
                    continue
                if value not in self.values:
                    return False
                if value in {
                    board[other_row][other_column]
                    for other_row, other_column in self._peers(row, column)
                }:
                    return False
        return True

    def _search(self, board):
        choice = self._best_empty_cell(board)
        if choice is None:
            return True
        row, column, candidates = choice
        for value in candidates:
            board[row][column] = value
            if self._search(board):
                return True
        board[row][column] = EMPTY
        return False

    def _best_empty_cell(self, board):
        best = None
        for row in range(self.rows):
            for column in range(self.columns):
                if board[row][column] != EMPTY:
                    continue
                candidates = self._candidates(board, row, column)
                if not candidates:
                    return row, column, set()
                if best is None or len(candidates) < len(best[2]):
                    best = row, column, candidates
                    if len(candidates) == 1:
                        return best
        return best

    def _candidates(self, board, row, column):
        used = {
            board[other_row][other_column]
            for other_row, other_column in self._peers(row, column)
        }
        return self.values - used

    def _peers(self, row, column):
        peers = {(row, other_column) for other_column in range(self.columns)}
        peers.update((other_row, column) for other_row in range(self.rows))
        peers.update(self.region_cells[self.regions[row][column]])
        peers.discard((row, column))
        return peers

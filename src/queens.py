from copy import deepcopy


EMPTY = 0
QUEEN = 1
MARK = 2


class QueensSolver:
    def __init__(self, board, regions):
        self.board = deepcopy(board)
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        if self.rows == 0 or self.cols == 0:
            raise ValueError("board must be non-empty")
        if any(len(row) != self.cols for row in board):
            raise ValueError("board must be rectangular")
        if len(regions) != self.rows or any(len(row) != self.cols for row in regions):
            raise ValueError("regions must match board dimensions")
        if self.rows != self.cols:
            raise ValueError("Queens requires a square board")
        self.regions = regions
        self.size = self.rows

    def solve(self):
        board = deepcopy(self.board)
        queens = []
        used_columns = set()
        used_regions = set()
        for row in range(self.size):
            for col in range(self.size):
                if board[row][col] == QUEEN:
                    region = self.regions[row][col]
                    if not self._can_place(
                        row, col, region, queens, used_columns, used_regions
                    ):
                        return None
                    queens.append((row, col))
                    used_columns.add(col)
                    used_regions.add(region)

        if not self._search(0, queens, used_columns, used_regions):
            return None
        return [[QUEEN if (row, col) in queens else EMPTY
                 for col in range(self.size)] for row in range(self.size)]

    def _search(self, row, queens, used_columns, used_regions):
        if row == self.size:
            return len(queens) == self.size
        if any(existing_row == row for existing_row, _ in queens):
            return self._search(row + 1, queens, used_columns, used_regions)

        for col in range(self.size):
            region = self.regions[row][col]
            if not self._can_place(
                row, col, region, queens, used_columns, used_regions
            ):
                continue
            queens.append((row, col))
            used_columns.add(col)
            used_regions.add(region)
            if self._search(row + 1, queens, used_columns, used_regions):
                return True
            queens.pop()
            used_columns.remove(col)
            used_regions.remove(region)
        return False

    @staticmethod
    def _can_place(row, col, region, queens, used_columns, used_regions):
        if col in used_columns:
            return False
        if region in used_regions:
            return False
        if any(abs(row - old_row) == 1 and abs(col - old_col) == 1
               for old_row, old_col in queens):
            return False
        return True

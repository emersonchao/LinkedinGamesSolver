from __future__ import annotations

from copy import deepcopy

UNKNOWN = 0
SUN = 1
MOON = 2


class TangoSolver:
    """Solve a Tango board.

    Rules implemented:
      * Equal numbers of SUN and MOON in every row/column.
      * No three identical symbols consecutively.
      * Relationship constraints:
          '=' means the two cells are equal.
          'x' means the two cells are different.
    """

    def __init__(self, board, horizontal=None, vertical=None):
        self.board = deepcopy(board)
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        if self.rows == 0 or self.cols == 0 or any(
            len(row) != self.cols for row in board
        ):
            raise ValueError("board must be a non-empty rectangular matrix")
        if self.rows % 2 or self.cols % 2:
            raise ValueError("Tango boards must have even row and column dimensions")

        self.h = horizontal or [[""] * (self.cols - 1) for _ in range(self.rows)]
        self.v = vertical or [[""] * self.cols for _ in range(self.rows - 1)]

    def solve(self):
        board = deepcopy(self.board)
        if self._propagate(board) and self._search(board):
            self.board = board
            return board
        return None

    def _search(self, board):
        if self._is_solved(board):
            return True

        cell = self._most_constrained_cell(board)
        if cell is None:
            return False

        r, c = cell
        for value in (SUN, MOON):
            board[r][c] = value
            snapshot = deepcopy(board)
            if self._propagate(snapshot) and self._search(snapshot):
                board[:] = snapshot
                return True
        board[r][c] = UNKNOWN
        return False

    def _propagate(self, board):
        changed = True
        while changed:
            changed = False

            if not self._valid_partial(board):
                return False

            for r in range(self.rows):
                for c in range(self.cols):
                    if board[r][c] == UNKNOWN:
                        for value in (SUN, MOON):
                            candidate = deepcopy(board)
                            candidate[r][c] = value
                            if not self._valid_partial(candidate):
                                other = MOON if value == SUN else SUN
                                if board[r][c] == UNKNOWN:
                                    board[r][c] = other
                                    changed = True
                                    break

            # Relationship constraints.
            for r in range(self.rows):
                for c in range(self.cols - 1):
                    rel = self.h[r][c]
                    if rel:
                        if not self._apply_relation(board, (r, c), (r, c + 1), rel):
                            return False

            for r in range(self.rows - 1):
                for c in range(self.cols):
                    rel = self.v[r][c]
                    if rel:
                        if not self._apply_relation(board, (r, c), (r + 1, c), rel):
                            return False

        return self._valid_partial(board)

    def _apply_relation(self, board, a, b, rel):
        ar, ac = a
        br, bc = b
        av, bv = board[ar][ac], board[br][bc]

        if rel == "=":
            if av != UNKNOWN and bv == UNKNOWN:
                board[br][bc] = av
            elif bv != UNKNOWN and av == UNKNOWN:
                board[ar][ac] = bv
            elif av != UNKNOWN and bv != UNKNOWN and av != bv:
                return False

        elif rel.lower() in ("x", "≠"):
            if av != UNKNOWN and bv == UNKNOWN:
                board[br][bc] = MOON if av == SUN else SUN
            elif bv != UNKNOWN and av == UNKNOWN:
                board[ar][ac] = MOON if bv == SUN else SUN
            elif av != UNKNOWN and bv != UNKNOWN and av == bv:
                return False
        else:
            raise ValueError(f"Unknown relation: {rel!r}")

        return True

    def _valid_partial(self, board):
        row_target = self.cols // 2
        column_target = self.rows // 2

        # Count constraints.
        for row in board:
            sun = row.count(SUN)
            moon = row.count(MOON)
            unknown = row.count(UNKNOWN)
            if sun > row_target or moon > row_target:
                return False
            if sun + unknown < row_target or moon + unknown < row_target:
                return False

        for c in range(self.cols):
            col = [board[r][c] for r in range(self.rows)]
            sun = col.count(SUN)
            moon = col.count(MOON)
            unknown = col.count(UNKNOWN)
            if sun > column_target or moon > column_target:
                return False
            if sun + unknown < column_target or moon + unknown < column_target:
                return False

        # No triples.
        for r in range(self.rows):
            for c in range(self.cols - 2):
                triple = board[r][c:c + 3]
                if UNKNOWN not in triple and len(set(triple)) == 1:
                    return False

        for c in range(self.cols):
            for r in range(self.rows - 2):
                triple = [board[r + i][c] for i in range(3)]
                if UNKNOWN not in triple and len(set(triple)) == 1:
                    return False

        # Relationships.
        for r in range(self.rows):
            for c in range(self.cols - 1):
                rel = self.h[r][c]
                if rel and not self._relation_valid(board[r][c], board[r][c + 1], rel):
                    return False

        for r in range(self.rows - 1):
            for c in range(self.cols):
                rel = self.v[r][c]
                if rel and not self._relation_valid(board[r][c], board[r + 1][c], rel):
                    return False

        return True

    @staticmethod
    def _relation_valid(a, b, rel):
        if a == UNKNOWN or b == UNKNOWN:
            return True
        if rel == "=":
            return a == b
        if rel.lower() in ("x", "≠"):
            return a != b
        raise ValueError(f"Unknown relation: {rel!r}")

    def _is_solved(self, board):
        return all(UNKNOWN not in row for row in board) and self._valid_partial(board)

    def _most_constrained_cell(self, board):
        candidates = []
        for r in range(self.rows):
            for c in range(self.cols):
                if board[r][c] == UNKNOWN:
                    score = 0
                    for rr, cc in ((r-1,c), (r+1,c), (r,c-1), (r,c+1)):
                        if 0 <= rr < self.rows and 0 <= cc < self.cols:
                            if board[rr][cc] != UNKNOWN:
                                score += 1
                    candidates.append((score, (r, c)))
        return max(candidates)[1] if candidates else None


def pretty(board):
    symbols = {UNKNOWN: ".", SUN: "☀", MOON: "☾"}
    return "\n".join(" ".join(symbols[x] for x in row) for row in board)


if __name__ == "__main__":
    puzzle = [
        [SUN, UNKNOWN, UNKNOWN, MOON],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN, UNKNOWN],
        [MOON, UNKNOWN, UNKNOWN, SUN],
    ]
    solver = TangoSolver(puzzle)
    solution = solver.solve()
    print(pretty(solution) if solution else "No solution")

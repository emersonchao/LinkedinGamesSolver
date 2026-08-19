from copy import deepcopy


class ZipSolver:
    def __init__(self, numbers, rows, columns, blocked_edges=None):
        if rows <= 0 or columns <= 0:
            raise ValueError("Zip board must be non-empty")
        if len(numbers) != rows or any(len(row) != columns for row in numbers):
            raise ValueError("numbers must match board dimensions")
        self.numbers = deepcopy(numbers)
        self.rows = rows
        self.columns = columns
        self.total = rows * columns
        self.blocked_edges = set(blocked_edges or ())
        self.targets = {}
        for row in range(rows):
            for column in range(columns):
                value = numbers[row][column]
                if value:
                    if value in self.targets:
                        raise ValueError(f"duplicate Zip number: {value}")
                    self.targets[value] = (row, column)
        if not self.targets or 1 not in self.targets:
            raise ValueError("Zip board must contain number 1")
        expected = set(range(1, max(self.targets) + 1))
        if set(self.targets) != expected:
            raise ValueError("Zip numbers must be consecutive starting at 1")

    def solve(self):
        path = [self.targets[1]]
        visited = {path[0]}
        if self._search(path, visited, 1):
            return path
        return None

    def _search(self, path, visited, next_number):
        if len(path) == self.total:
            return next_number == max(self.targets)

        row, column = path[-1]
        candidates = []
        for neighbor in self._neighbors(row, column):
            if neighbor in visited:
                continue
            neighbor_number = self.numbers[neighbor[0]][neighbor[1]]
            if neighbor_number and neighbor_number != next_number + 1:
                continue
            candidates.append(neighbor)

        candidates.sort(key=lambda cell: self._available_degree(cell, visited))
        for candidate in candidates:
            visited.add(candidate)
            path.append(candidate)
            candidate_number = self.numbers[candidate[0]][candidate[1]]
            advanced = next_number + 1 if candidate_number else next_number
            if candidate_number == next_number + 1:
                advanced = candidate_number
            if self._search(path, visited, advanced):
                return True
            path.pop()
            visited.remove(candidate)
        return False

    def _available_degree(self, cell, visited):
        return sum(neighbor not in visited for neighbor in self._neighbors(*cell))

    def _neighbors(self, row, column):
        for next_row, next_column in (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        ):
            if 0 <= next_row < self.rows and 0 <= next_column < self.columns:
                edge = frozenset(((row, column), (next_row, next_column)))
                if edge not in self.blocked_edges:
                    yield next_row, next_column

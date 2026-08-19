from .sudoku import EMPTY


class LinkedInSudokuAdapter:
    def __init__(self, page):
        self.page = page

    def _cells(self):
        return self.page.locator(".sudoku-grid .sudoku-cell")

    async def read_board(self):
        cells = self._cells()
        await cells.first.wait_for(state="visible", timeout=15000)
        count = await cells.count()
        if count == 0:
            raise ValueError("Mini Sudoku grid contains no cells")

        values = []
        classes = []
        for index in range(count):
            cell = cells.nth(index)
            text = (await cell.inner_text()).strip()
            values.append(int(text) if text else EMPTY)
            classes.append((await cell.get_attribute("class") or "").split())

        columns = self._column_count(classes)
        if count % columns:
            raise ValueError("Mini Sudoku grid cells are not rectangular")
        rows = count // columns
        board = [values[start:start + columns] for start in range(0, count, columns)]
        regions = self._regions(classes, rows, columns)
        return board, regions

    @staticmethod
    def _column_count(classes):
        bottom_left = "sudoku-cell-border-bottom-left"
        bottom_right = "sudoku-cell-border-bottom-right"
        bottom_left_indices = [
            index for index, cell_classes in enumerate(classes)
            if bottom_left in cell_classes
        ]
        bottom_right_indices = [
            index for index, cell_classes in enumerate(classes)
            if bottom_right in cell_classes
        ]
        if len(bottom_left_indices) != 1 or len(bottom_right_indices) != 1:
            raise ValueError("Could not determine Mini Sudoku grid width")
        return bottom_right_indices[0] - bottom_left_indices[0] + 1

    @staticmethod
    def _regions(classes, rows, columns):
        region_ids = [[None] * columns for _ in range(rows)]
        next_region = 0
        for row in range(rows):
            for column in range(columns):
                if region_ids[row][column] is not None:
                    continue
                region_ids[row][column] = next_region
                pending = [(row, column)]
                while pending:
                    current_row, current_column = pending.pop()
                    current_classes = classes[current_row * columns + current_column]
                    neighbors = []
                    if current_column > 0 and "sudoku-cell-wall-left" not in current_classes:
                        neighbors.append((current_row, current_column - 1))
                    if current_column + 1 < columns and "sudoku-cell-wall-right" not in current_classes:
                        neighbors.append((current_row, current_column + 1))
                    if current_row > 0 and "sudoku-cell-wall-top" not in current_classes:
                        neighbors.append((current_row - 1, current_column))
                    if current_row + 1 < rows and "sudoku-cell-wall-bottom" not in current_classes:
                        neighbors.append((current_row + 1, current_column))
                    for neighbor_row, neighbor_column in neighbors:
                        if region_ids[neighbor_row][neighbor_column] is None:
                            region_ids[neighbor_row][neighbor_column] = next_region
                            pending.append((neighbor_row, neighbor_column))
                next_region += 1
        return region_ids

    async def fill_solution(self, solution):
        cells = self._cells()
        columns = len(solution[0])
        number_buttons = {
            int(await button.get_attribute("data-number")): button
            for button in await self.page.locator(".sudoku-input-button[data-number]").all()
            if (await button.get_attribute("data-number")).isdigit()
        }
        for row, values in enumerate(solution):
            for column, value in enumerate(values):
                cell = cells.nth(row * columns + column)
                if "sudoku-cell-prefilled" in (await cell.get_attribute("class") or ""):
                    continue
                current = (await cell.inner_text()).strip()
                if current == str(value):
                    continue
                await cell.click()
                await number_buttons[value].click()
                await cell.get_by_text(str(value), exact=True).wait_for(
                    state="visible", timeout=2000
                )

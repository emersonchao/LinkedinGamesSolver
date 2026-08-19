import re
import asyncio

from .zip import ZipSolver


_NUMBER_LABEL = re.compile(r"^Number (?P<number>\d+)$")


class LinkedInZipAdapter:
    def __init__(self, page):
        self.page = page

    def _cells(self):
        return self.page.locator(
            '[data-testid="interactive-grid"] [data-testid^="cell-"][data-cell-idx]'
        )

    async def read_board(self):
        cells = self._cells()
        await cells.first.wait_for(state="visible", timeout=15000)
        count = await cells.count()
        if count == 0:
            raise ValueError("Zip grid contains no cells")
        await cells.nth(count - 1).wait_for(state="visible", timeout=15000)

        numbers = [0] * count
        wall_classes = []
        centers = []
        for index in range(count):
            cell = cells.nth(index)
            label = await cell.get_attribute("aria-label") or ""
            match = _NUMBER_LABEL.match(label)
            if match:
                numbers[index] = int(match["number"])
            wall_classes.append(
                await cell.locator("[class*='a0e6f3f9']").evaluate_all(
                    "els => els.map(element => element.className).join(' ')"
                )
            )
            box = None
            for _ in range(10):
                box = await cell.bounding_box()
                if box is not None:
                    break
                await asyncio.sleep(0.05)
            if box is None:
                raise ValueError(f"Zip cell {index} has no visible bounds")
            centers.append((box["x"] + box["width"] / 2, box["y"] + box["height"] / 2))

        rows, columns = self._dimensions(centers)
        board = [numbers[start:start + columns] for start in range(0, count, columns)]
        coordinate_grid = [
            centers[start:start + columns] for start in range(0, count, columns)
        ]
        blocked_edges = self._blocked_edges(wall_classes, rows, columns)
        return board, coordinate_grid, blocked_edges

    @staticmethod
    def _blocked_edges(wall_classes, rows, columns):
        directions = {
            "_2826cf6d": ((1, 0),),
            "d5b3f118": ((0, 1),),
            "_8bc723f0": ((0, -1),),
        }
        blocked = set()
        for index, class_name in enumerate(wall_classes):
            row, column = divmod(index, columns)
            for token, offsets in directions.items():
                if token not in class_name:
                    continue
                for row_offset, column_offset in offsets:
                    neighbor = (row + row_offset, column + column_offset)
                    if 0 <= neighbor[0] < rows and 0 <= neighbor[1] < columns:
                        blocked.add(frozenset({(row, column), neighbor}))
        return blocked

    @staticmethod
    def _dimensions(centers):
        row_tolerance = min(
            abs(centers[index][1] - centers[index - 1][1])
            for index in range(1, len(centers))
            if centers[index][1] != centers[index - 1][1]
        ) / 2 if any(
            centers[index][1] != centers[index - 1][1]
            for index in range(1, len(centers))
        ) else 1
        row_values = []
        for _, y in centers:
            if not row_values or abs(y - row_values[-1]) > row_tolerance:
                row_values.append(y)
        if len(centers) % len(row_values):
            raise ValueError("Zip grid cells are not rectangular")
        return len(row_values), len(centers) // len(row_values)

    async def fill_solution(self, path, coordinate_grid):
        points = [coordinate_grid[row][column] for row, column in path]
        if not points:
            raise ValueError("Zip solution path is empty")
        await self.page.mouse.move(*points[0])
        await self.page.mouse.down()
        try:
            for point in points[1:]:
                await self.page.mouse.move(*point, steps=2)
        finally:
            await self.page.mouse.up()

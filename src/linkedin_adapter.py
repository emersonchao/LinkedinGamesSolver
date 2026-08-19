from dataclasses import dataclass
from .tango import MOON, SUN, UNKNOWN


@dataclass
class Cell:
    row: int
    col: int
    value: int


class LinkedInTangoAdapter:
    """DOM-specific boundary.

    Keep all LinkedIn selectors and DOM interpretation here. The solver should
    never need to know how the browser represents a cell.
    """

    def __init__(self, page):
        self.page = page

    async def read_board(self):
        cells = self.page.locator(
            '[data-testid="interactive-grid"] [data-testid^="cell-"][data-cell-idx]'
        )
        await cells.first.wait_for(state="visible", timeout=15000)
        values = await cells.evaluate_all(
            r"""
            cells => cells.map(cell => ({
                index: Number(cell.dataset.cellIdx),
                position: cell.getAttribute('aria-describedby')
                    ?.match(/-(\d+)-(\d+)$/)?.slice(1).map(Number),
                value: cell.querySelector(
                    'svg[aria-label="Sun"], svg[aria-label="Moon"], ' +
                    'svg[aria-label="Empty"]'
                )?.getAttribute('aria-label')
            }))
            """
        )

        symbols = {"Sun": SUN, "Moon": MOON, "Empty": UNKNOWN}
        positions = {}
        for cell in values:
            if not cell["position"] or len(cell["position"]) != 2:
                raise ValueError(f"Invalid Tango cell position: {cell}")
            position = tuple(cell["position"])
            positions[position] = cell

        rows = max(row for row, _ in positions) + 1
        columns = max(column for _, column in positions) + 1
        if len(positions) != rows * columns:
            raise ValueError("Tango cell positions do not form a complete rectangle")

        board = [[UNKNOWN for _ in range(columns)] for _ in range(rows)]
        for cell in values:
            row, col = cell["position"]
            try:
                board[row][col] = symbols[cell["value"]]
            except KeyError as exc:
                raise ValueError(f"Unknown Tango cell value: {cell['value']!r}") from exc
        return board

    async def read_relationships(self):
        board = await self.read_board()
        rows = len(board)
        columns = len(board[0])
        horizontal = [[""] * (columns - 1) for _ in range(rows)]
        vertical = [[""] * columns for _ in range(rows - 1)]
        edges = await self.page.locator(
            '[data-testid="interactive-grid"] [data-testid^="edge-"]'
        ).evaluate_all(
            """
            edges => edges.map(edge => {
                const cell = edge.closest('[data-testid^="cell-"]');
                const cellBox = cell.getBoundingClientRect();
                const edgeBox = edge.getBoundingClientRect();
                return {
                    cellIndex: Number(cell.dataset.cellIdx),
                    relation: edge.getAttribute('aria-label'),
                    horizontalDistance: Math.abs(
                        edgeBox.left + edgeBox.width / 2 - cellBox.right
                    ),
                    verticalDistance: Math.abs(
                        edgeBox.top + edgeBox.height / 2 - cellBox.bottom
                    )
                };
            })
            """
        )
        for edge in edges:
            row, col = divmod(edge["cellIndex"], columns)
            relation = "=" if edge["relation"] == "Equal" else "x"
            is_horizontal = edge["horizontalDistance"] < edge["verticalDistance"]
            if is_horizontal and col < columns - 1:
                horizontal[row][col] = relation
            elif not is_horizontal and row < rows - 1:
                vertical[row][col] = relation
            else:
                raise ValueError(f"Invalid Tango edge position: {edge}")
        return horizontal, vertical

    async def fill_solution(self, solution):
        cells = self.page.locator(
            '[data-testid="interactive-grid"] [data-testid^="cell-"][data-cell-idx]'
        )
        desired_symbols = {SUN: "Sun", MOON: "Moon"}
        columns = len(solution[0])
        for row_index, desired_row in enumerate(solution):
            for column, desired_value in enumerate(desired_row):
                cell = cells.nth(row_index * columns + column)
                if await cell.get_attribute("aria-disabled") == "true":
                    continue
                for _ in range(3):
                    current = await cell.locator(
                        'svg[aria-label="Sun"], svg[aria-label="Moon"], ' +
                        'svg[aria-label="Empty"]'
                    ).get_attribute("aria-label")
                    if current == desired_symbols[desired_value]:
                        break
                    await cell.click()
                else:
                    raise RuntimeError(
                        f"Could not set Tango cell ({row_index}, {column}) to "
                        f"{desired_symbols[desired_value]}"
                    )

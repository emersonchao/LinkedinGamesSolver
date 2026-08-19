import re

from playwright.async_api import expect

from .queens import EMPTY, MARK, QUEEN


_CELL_LABEL = re.compile(
    r"^(?P<state>Empty|X|Cross|Queen)(?: cell)? of color (?P<region>.*), "
    r"row (?P<row>\d+), column (?P<column>\d+)$"
)

_STATE_VALUES = {"Empty": EMPTY, "X": MARK, "Cross": MARK, "Queen": QUEEN}


class LinkedInQueensAdapter:
    def __init__(self, page):
        self.page = page

    def _cells(self):
        return self.page.locator(
            '[data-testid="interactive-grid"] [data-testid^="cell-"][data-cell-idx]'
        )

    async def read_board(self):
        cells = self._cells()
        await cells.first.wait_for(state="visible", timeout=15000)
        labels = await cells.evaluate_all(
            "cells => cells.map(cell => ({index: Number(cell.dataset.cellIdx), "
            "label: cell.getAttribute('aria-label')}))"
        )
        parsed = []
        for cell in labels:
            match = _CELL_LABEL.match(cell["label"] or "")
            if not match:
                raise ValueError(f"Invalid Queens cell label: {cell}")
            parsed.append(
                {
                    "index": cell["index"],
                    "row": int(match["row"]) - 1,
                    "column": int(match["column"]) - 1,
                    "region": match["region"],
                    "state": _STATE_VALUES[match["state"]],
                }
            )

        rows = max(cell["row"] for cell in parsed) + 1
        columns = max(cell["column"] for cell in parsed) + 1
        board = [[EMPTY] * columns for _ in range(rows)]
        regions = [[None] * columns for _ in range(rows)]
        for cell in parsed:
            board[cell["row"]][cell["column"]] = cell["state"]
            regions[cell["row"]][cell["column"]] = cell["region"]
        return board, regions

    async def fill_solution(self, solution):
        cells = self._cells()
        for index, desired_row in enumerate(solution):
            for column, desired in enumerate(desired_row):
                cell = cells.nth(index * len(desired_row) + column)
                if await cell.get_attribute("aria-disabled") == "true":
                    continue
                for _ in range(4):
                    label = await cell.get_attribute("aria-label") or ""
                    match = _CELL_LABEL.match(label)
                    if not match:
                        raise ValueError(f"Invalid Queens cell label after click: {label!r}")
                    current = _STATE_VALUES[match["state"]]
                    if current == desired:
                        break
                    await cell.click()
                    await expect(cell).not_to_have_attribute(
                        "aria-label", label, timeout=2000
                    )
                else:
                    raise RuntimeError(
                        f"Could not set Queens cell ({index}, {column}) to {desired}"
                    )

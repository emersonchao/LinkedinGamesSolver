# LinkedIn Games Solver - v0.1

A local learning project for solving deterministic LinkedIn-style logic games.

## Current implementation

- Tango solver using constraint propagation and backtracking
- Unit tests for the solver
- Playwright browser runner with persistent login state
- DOM exploration workflow for games without a solver yet
- Isolated game adapters for LinkedIn-specific DOM behavior

## Setup

```bash
python -m venv .venv

# Git Bash on Windows:
source .venv/Scripts/activate

# PowerShell:
.venv\Scripts\Activate.ps1

# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
playwright install chromium
pytest
```

The first browser run may require a manual LinkedIn login. Login state is kept
in the local `.browser-profile` directory, which is excluded from Git.

## Run a solver

Tango is the default game:

```bash
python -m src.browser
```

Select a game explicitly:

```bash
python -m src.browser tango
```

The runner opens LinkedIn Games, navigates to the selected game, reads the
board, solves it, and enters the solution. The browser stays open until you
close the window.

## Explore a game

Use the exploration workflow to capture a game DOM before implementing its
solver:

```bash
# Open Queens and capture snapshots every five seconds
python -m src.explore queens

# Capture snapshots every ten seconds
python -m src.explore queens --interval 10
```

Snapshots are saved under `artifacts/` as HTML, screenshots, visible text, and
interactive-element metadata. The browser remains open until you close it.

Queens is supported by the solver runner as well:

```bash
python -m src.browser queens
```

Note: Games can solve so quickly that LinkedIn may report an issue saving the
results. Add pacing between solution inputs so LinkedIn has time to record the
completion; this is not handled yet.

Mini Sudoku is also supported:

```bash
python -m src.browser mini-sudoku
```

Zip is also supported:

```bash
python -m src.browser zip
```

## Run the solver directly

Run the pure Python Tango solver without Playwright:

```bash
python -m src.tango
pytest
```

Use this only for your own account and avoid bypassing CAPTCHAs, rate limits, or
other anti-automation controls.

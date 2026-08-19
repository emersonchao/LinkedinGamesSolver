import asyncio
from datetime import datetime
from pathlib import Path

from playwright.async_api import async_playwright

from .browser_support import capture_page_snapshot, launch_context, open_game
from .browser_support import snapshot_loop, wait_for_browser_close
from .game_registry import get_game


async def run_game(
    game_name: str,
    *,
    explore: bool = False,
    interval_seconds: int = 5,
    artifacts_dir: Path = Path("artifacts"),
):
    game = get_game(game_name)
    profile_dir = Path(__file__).resolve().parent.parent / ".browser-profile"

    async with async_playwright() as playwright:
        context = await launch_context(playwright, profile_dir)
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://www.linkedin.com/games/", wait_until="domcontentloaded")
        await open_game(page, game.name, game.slug, game.container_test_id)
        await capture_page_snapshot(
            page,
            artifacts_dir / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{game.slug}-initial",
        )

        if not explore:
            if game.solve is None:
                raise RuntimeError(
                    f"{game.name} has no solver yet; run with --explore to inspect it"
                )
            await asyncio.sleep(0.5) #prevent saving issues from solving too fast
            await game.solve(page)

        snapshot_task = asyncio.create_task(
            snapshot_loop(page, artifacts_dir / game.slug, interval_seconds)
        )
        print(f"{game.name} opened. Browser will remain open until you close it.")
        await wait_for_browser_close(context, snapshot_task)


async def run_from_command_line(default_explore=False):
    import argparse

    parser = argparse.ArgumentParser(description="Run a LinkedIn game flow")
    parser.add_argument(
        "game",
        choices=("tango", "queens", "mini-sudoku", "zip"),
        nargs="?",
        default="tango",
    )
    parser.add_argument("--explore", action="store_true", default=default_explore)
    parser.add_argument("--interval", type=int, default=5)
    args = parser.parse_args()
    await run_game(args.game, explore=args.explore, interval_seconds=args.interval)


if __name__ == "__main__":
    asyncio.run(run_from_command_line())

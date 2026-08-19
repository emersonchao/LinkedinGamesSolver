import asyncio
import json
from contextlib import suppress
from datetime import datetime
from pathlib import Path

from playwright.async_api import Page
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright


async def launch_context(playwright, profile_dir):
    return await playwright.chromium.launch_persistent_context(
        user_data_dir=str(profile_dir),
        channel="msedge",
        headless=False,
    )


async def capture_page_snapshot(page: Page, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    await page.screenshot(path=str(output_dir / "page.png"), full_page=True)
    (output_dir / "page.html").write_text(await page.content(), encoding="utf-8")
    (output_dir / "visible-text.txt").write_text(
        await page.locator("body").inner_text(), encoding="utf-8"
    )
    elements = await page.locator(
        "button, [role], [aria-label], [data-testid], input, [contenteditable='true']"
    ).evaluate_all(
        """
        elements => elements.map((element, index) => ({
            index,
            tag: element.tagName.toLowerCase(),
            role: element.getAttribute('role'),
            ariaLabel: element.getAttribute('aria-label'),
            testId: element.getAttribute('data-testid'),
            title: element.getAttribute('title'),
            text: (element.innerText || '').trim(),
            className: element.className,
            outerHTML: element.outerHTML.slice(0, 1000)
        }))
        """
    )
    (output_dir / "interactive-elements.json").write_text(
        json.dumps(elements, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Snapshot saved to:", output_dir)


async def snapshot_loop(page: Page, output_dir: Path, interval_seconds: int):
    while True:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        await capture_page_snapshot(page, output_dir / timestamp)
        await asyncio.sleep(interval_seconds)


async def open_game(page: Page, title: str, slug: str, container_test_id=None):
    container = (
        page.locator(f'[data-testid="{container_test_id}"]')
        if container_test_id
        else None
    )
    if f"/games/{slug}" in page.url:
        if container:
            await container.wait_for(state="visible", timeout=15000)
        else:
            await page.locator("body").wait_for(state="visible", timeout=15000)
        await wait_for_game_render(page)
        return

    link = page.locator(f'a[href*="/games/{slug}"]').first
    try:
        await link.wait_for(state="visible", timeout=15000)
    except PlaywrightTimeoutError:
        link = page.get_by_text(title, exact=True).first
        try:
            await link.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise RuntimeError(
                f"Could not find the {title} game link on the games page"
            ) from exc

    await link.click()
    await page.wait_for_url(f"**/games/{slug}**", timeout=15000)
    if container:
        await container.wait_for(state="visible", timeout=15000)
    else:
        await page.locator("body").wait_for(state="visible", timeout=15000)
    await wait_for_game_render(page)
    if f"/games/{slug}" not in page.url:
        raise RuntimeError(f"{title} link opened an unexpected URL: {page.url}")


async def wait_for_game_render(page: Page):
    loader = page.locator('[aria-label="Loading game"]')
    await loader.wait_for(state="hidden", timeout=30000)


async def wait_for_browser_close(context, snapshot_task):
    try:
        await context.wait_for_event("close")
    finally:
        snapshot_task.cancel()
        with suppress(asyncio.CancelledError):
            await snapshot_task

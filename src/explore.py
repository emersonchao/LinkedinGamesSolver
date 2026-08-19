import asyncio

from .runner import run_from_command_line


if __name__ == "__main__":
    asyncio.run(run_from_command_line(default_explore=True))

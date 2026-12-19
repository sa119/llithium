import discord
import asyncio
import os
import logging
import argparse

from discord.ext import commands
from dotenv import load_dotenv

import music_service


logger = logging.getLogger(__name__)


class NEOBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.voice_states = True

        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )

    async def setup_hook(self):
        await music_service.initialize(self)
        await self.tree.sync()


    async def on_ready(self):
        logger.info(
            f"NEO Online | {self.user} | "
            f"{len(self.guilds)} Guilds"
        )

        await self.change_presence(
            activity=discord.Game("MUSIC NEO")
        )


async def main():
    load_dotenv()

    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%H:%M:%S"
    )

    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError("DISCORD_TOKEN is not configured")

    bot = NEOBot()

    async with bot:
        await bot.start(token)


if __name__ == "__main__":
    asyncio.run(main())


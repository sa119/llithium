import discord
import io
import re
from discord.ext import commands, tasks
from discord import app_commands
from discord import ui
import yt_dlp
import asyncio
import os
import json
import logging
import logging.handlers
from pathlib import Path
import argparse
from dotenv import load_dotenv
import search
import music_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


logging.basicConfig(
    level=logging.DEBUG,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
    datefmt="%H:%M:%S"
)

class MusicSearchModal(ui.Modal, title="음악 검색"):
    keyword_input = ui.TextInput(
        label="검색어 또는 URL",
        placeholder="곡 제목, 아티스트 이름 또는 유튜브 링크를 입력하세요.",
        required=True,
        max_length=100
    )

    async def on_submit(self, interaction: discord.Interaction):

        await interaction.response.defer(ephemeral=True)
        keyword = self.keyword_input.value.strip()
        url_start = "https://"

        output = None

        if keyword.startswith(url_start):
            output = await search.url_search(keyword)

            if not output:
                await interaction.followup.send("❌ 링크 처리중 문제가 발생했습니다.", ephemeral=True)
                return
            
            return

        output = await search.search_word(keyword)

        if not output:
            await interaction.followup.send("❌ 검색 결과가 없습니다.", ephemeral=True)

        return await music_service.song_selection(interaction=interaction, keyword=keyword, entries=output)

        
class MusicControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # 타임아웃 없이 계속 유지

    @discord.ui.button(label="검색", style=discord.ButtonStyle.primary, emoji="🔎", custom_id="music_ctrl_search")
    async def search_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(MusicSearchModal())

    @discord.ui.button(label="⏭️ 스킵", style=discord.ButtonStyle.secondary, custom_id="music_ctrl_skip")
    async def skip_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label="⏹️ 종료", style=discord.ButtonStyle.danger, custom_id="music_ctrl_stop")
    async def stop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label="📜 예약 리스트", style=discord.ButtonStyle.success, custom_id="music_ctrl_queue")
    async def queue_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label="🤖 추가 예정", style=discord.ButtonStyle.gray, custom_id="music_ctrl_auto")
    async def auto_button(self, interaction: discord.Interaction, button: discord.ui.Button):
       pass

    @discord.ui.button(label="🔗 플레이 리스트 연동", style=discord.ButtonStyle.gray, custom_id="music_ctrl_playlist")
    async def playlist_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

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
        # 확장 모듈 로드
        # await self.load_extension("music.commands")

        # 슬래시 명령어 동기화
        await self.tree.sync()

    async def on_ready(self):
        logging.info(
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
        format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s"
    )

    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError("DISCORD_TOKEN is not configured")

    bot = NEOBot()

    async with bot:
        await bot.start(token)


if __name__ == "__main__":
    asyncio.run(main())


import discord
import io
from discord.ext import commands, tasks
from discord import app_commands
from discord import ui
import yt_dlp
import asyncio
import os
import json
import logging
import logging.handlers
import uuid
from pathlib import Path
import models
import search
import music_service
import music_queue

queue = music_queue.Queue()

def make_track(data):

    thumbnails = data.get("thumbnails") or []
    duration = data.get("duration")

    return models.Track(
        title=data["title"],
        web_url=data.get("webpage_url") or data["url"],
        duration=int(duration) if duration is not None else None,
        uploader=data.get("uploader") or data.get("channel"),
        thumbnail=data.get("thumbnail") or (
            thumbnails[-1]["url"] if thumbnails else None
        )
    )

class song_selectionView(discord.ui.View):
    def __init__(self, entries):
        self.entries = entries
        
        super().__init__(timeout=None) # 타임아웃 없이 계속 유지

    @discord.ui.button(label="1️⃣", style=discord.ButtonStyle.primary)
    async def num1_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        output = select_song(entries=self.entries, num=0, interaction=interaction)
        await select_song(interaction=interaction, output=output)
        
    @discord.ui.button(label="2️⃣", style=discord.ButtonStyle.primary)
    async def num2_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        output = select_song(entries=self.entries, num=1, interaction=interaction)
        await select_song(interaction=interaction, output=output)
        
    @discord.ui.button(label="3️⃣", style=discord.ButtonStyle.primary)
    async def num3_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        output = select_song(entries=self.entries, num=2, interaction=interaction)
        await select_song(interaction=interaction, output=output)
        
    @discord.ui.button(label="4️⃣", style=discord.ButtonStyle.primary)
    async def num4_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        output = select_song(entries=self.entries, num=3, interaction=interaction)
        await select_song(interaction=interaction, output=output)   
        
    @discord.ui.button(label="5️⃣", style=discord.ButtonStyle.primary)
    async def num5_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        output = select_song(entries=self.entries, num=4, interaction=interaction)
        await select_song(interaction=interaction, output=output)

async def select_msg(interaction: discord.Interaction, output: bool | dict) -> None:

    if output:
        await interaction.followup.send(f"✅ 예약됨: **{output["title"]}**", ephemeral=True)
    else:
        await interaction.followup.send(f"❌ 문제가 발생했습니다!", ephemeral=True)


def select_song(entries: list, num: int, interaction: discord.Interaction) -> bool:

    try:
        entry = entries[num]
    except IndexError:
        return False
    
    if not interaction.guild_id:
        return False
    
    queue.add_track(gid=interaction.guild_id, track=make_track(entries[num]))
    return entries[num]

async def song_selection(entries, keyword, interaction): #임베드(검색)
    selection_text = ""
       
    for i, entry in enumerate(entries):
        selection_text += f"{i+1} **{entry['title']}**\n"
        
    embed = discord.Embed(title=f"'{keyword}' 검색 결과", description=selection_text, color=discord.Color.blue())

    embed.set_footer(text="원하는 번호의 버튼를 눌러주세요.")

    await interaction.followup.send(embed=embed, view=song_selectionView(entries), ephemeral=True)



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

        return await song_selection(interaction=interaction, keyword=keyword, entries=output)

        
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


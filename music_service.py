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

class song_selectionView(discord.ui.View):
    def __init__(self, entries):
        self.entries = entries
        
        super().__init__(timeout=None) # 타임아웃 없이 계속 유지

    @discord.ui.button(label="1️⃣", style=discord.ButtonStyle.primary)
    async def num1_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        song_select_num = 0
        
    @discord.ui.button(label="2️⃣", style=discord.ButtonStyle.primary)
    async def num2_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        song_select_num = 1
        
    @discord.ui.button(label="3️⃣", style=discord.ButtonStyle.primary)
    async def num3_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        song_select_num = 2
        
    @discord.ui.button(label="4️⃣", style=discord.ButtonStyle.primary)
    async def num4_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        song_select_num = 3
        
    @discord.ui.button(label="5️⃣", style=discord.ButtonStyle.primary)
    async def num5_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        song_select_num = 4


async def song_selection(entries, keyword, interaction): #임베드(검색)
    selection_text = ""
       
    for i, entry in enumerate(entries):
        selection_text += f"{i+1} **{entry['title']}**\n"
        
    embed = discord.Embed(title=f"'{keyword}' 검색 결과", description=selection_text, color=discord.Color.blue())

    embed.set_footer(text="원하는 번호의 버튼를 눌러주세요.")

    await interaction.followup.send(embed=embed, view=song_selectionView(entries), ephemeral=True)


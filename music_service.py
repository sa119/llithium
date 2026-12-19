import discord
import io
from discord.ext import commands, tasks
from discord import app_commands
from discord import ui
import os
import json
import logging
import logging.handlers
import uuid
from pathlib import Path
import models
import search
import music_queue
from player import Player
from smart_streams import SmartStreams
from contextlib import AsyncExitStac
import db


logger = logging.getLogger(__name__)
queue = music_queue.Queue()
player: Player | None = None
client: SmartStreams = None
bot: discord.Client
music_db: db.DB

async def initialize(init_bot: discord.Client) -> None:
    global player, client, bot, music_db
    player = Player(bot)
    client = SmartStreams()
    music_db = db.DB("music.db")
    music_db.connect()
    bot = init_bot



def make_track(data):

    thumbnails = data.get("thumbnails") or []
    duration = data.get("duration")

    return models.Track(
        title=data["title"],
        web_url=data.get("webpage_url") or data["url"],
        vid=data["id"],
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


async def select_song(entries: list, num: int, interaction: discord.Interaction) -> bool:

    try:
        entry = entries[num]
    except IndexError:
        return False
    
    if not interaction.guild_id:
        return False
    
    await reserve(gid=interaction.guild_id, track=make_track(entries[num]))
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

            await select_msg(interaction=interaction, output=output)

            await reserve(gid=interaction.guild_id, track=output)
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
        await interaction.response.defer(ephemeral=True)

        gid = interaction.guild_id

        if gid is None or player is None:
            await interaction.followup.send("❌ 문제가 발생했습니다!", ephemeral=True)
            return

        if player.get_voice(gid):

            if not player.is_active(gid):
                await interaction.followup.send("❌ 재생 중인 곡이 없습니다!", ephemeral=True)
                return

            client.skip(str(gid))
            await interaction.followup.send("⏭️ 곡을 스킵했습니다.", ephemeral=True)

        else:

            await interaction.followup.send("❌ 봇이 음성방에 없습니다!", ephemeral=True)


    @discord.ui.button(label="⏹️ 종료", style=discord.ButtonStyle.danger, custom_id="music_ctrl_stop")
    async def stop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)

        gid = interaction.guild_id

        if gid is None or player is None:
            await interaction.followup.send("❌ 문제가 발생했습니다!", ephemeral=True)
            return

        queue.clear_all(gid=gid)

        if player.get_voice(gid):

            await player.disconnect(gid=gid)
            await interaction.followup.send("⏹️ 봇을 종료했습니다.", ephemeral=True)

        else:

            await interaction.followup.send("❌ 봇이 음성방에 없습니다!", ephemeral=True)

    @discord.ui.button(label="📜 예약 리스트", style=discord.ButtonStyle.success, custom_id="music_ctrl_queue")
    async def queue_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label="🤖 추가 예정", style=discord.ButtonStyle.gray, custom_id="music_ctrl_auto")
    async def auto_button(self, interaction: discord.Interaction, button: discord.ui.Button):
       pass

    @discord.ui.button(label="🔗 플레이 리스트 연동", style=discord.ButtonStyle.gray, custom_id="music_ctrl_playlist")
    async def playlist_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

async def reserve(gid: int, track: models.Track) -> None:

    if player.is_active(gid):

        await client.enqueue(name=str(gid), paths=[track.web_url])
        await queue.add_track(gid, track)

    else:
        await client.create_stream(name=str(gid), paths=[models.Track])

    await ensure_playing(gid)  # 재생 트리거

async def enqueue(name: int, path: models.Track) -> None:

    await client.enqueue(name=str(name), paths=[path.web_url])

async def ensure_playing(gid: int):

    if player.is_active(gid):
        return

    track = queue.next_track(gid)

    if track is None:
        return

    source = await client.stream_url(str(gid))

    player.play(
        gid=gid,
        source=source,
        on_finish=ensure_playing
    )

async def update_dashboard_embed(dashboard: models.Dashboard) -> None:
    # 대시보드 메시지(현재 재생 곡 표시)를 수정하는 함수
    
    
    # 채널 ID나 메시지 ID가 없으면 중단
    if music_db.get_dashboard(dashboard.gid):
        return

    # 1. 채널 객체 가져오기 (캐시에 없으면 API 직접 호출)
    channel = bot.get_channel(dashboard.chan_id)
    if not channel:
        try:
            channel = await bot.fetch_channel(dashboard.chan_id)
        except (discord.NotFound, discord.Forbidden):
            print("❌ 대시보드 채널을 찾을 수 없습니다.")
            return

    # 2. 메시지 가져오기
    try:
        target_message = await channel.fetch_message(dashboard.msg_id)
    except discord.NotFound:
        print("❌ 대시보드 메시지를 찾을 수 없습니다. (메시지가 삭제됨)")
        return
    except discord.Forbidden:
        print("❌ 메시지를 가져올 권한이 없습니다.")
        return

    # 3. 임베드 내용 구성
    if current_song:
        if current_song.get("cache_path") and os.path.isfile(current_song.get("cache_path")):
            title_text = f"🎵 현재 재생 중: **{current_song['title']}**(캐시됨)"
        else:
            title_text = f"🎵 현재 재생 중: **{current_song['title']}**"
    else:
        title_text = "🎵 현재 재생 중인 음악이 없습니다."

    embed = discord.Embed(
        title="🎧 뮤직 컨트롤 패널",
        description="아래 버튼을 눌러 음악을 제어하세요.\n링크도 검색 가능합니다!",
        color=discord.Color.gold()
    )
    embed.add_field(name="Now Playing", value=title_text, inline=False)

    file = None

    if current_song and current_song.get("thumbnail"):
        embed.set_image(url=current_song["thumbnail"])
    else:
        file = discord.File(
            "default-thumbnail/default-thumbnail.png",
            filename="default-thumbnail.png"
        )
        embed.set_image(url="attachment://default-thumbnail.png")

    queue_count = len(music_queue) if 'music_queue' in globals() else 0

    embed.set_footer(
        text=f"현재 대기열: {queue_count}곡 | 등록된 플레이리스트: {len(play_list_buffer)}개"
    )

    try:
        if file:
            await target_message.edit(
                embed=embed,
                view=MusicControlView(),
                attachments=[file]
            )
        else:
            await target_message.edit(
                embed=embed,
                view=MusicControlView(),
                attachments=[]
            )
    except discord.HTTPException as e:
        print(f"대시보드 갱신 에러: {e}")

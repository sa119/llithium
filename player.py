import discord
import asyncio
import logging

logger = logging.getLogger(__name__)

class Player:
    def __init__(self, bot: discord.Client):
        self.bot = bot

    async def connect(self, channel: discord.VoiceChannel) -> discord.VoiceClient:

        return await channel.connect()

    def get_voice(self, gid: int) -> discord.VoiceClient | None:

        guild = self.bot.get_guild(gid)

        if guild is None:
            return None

        return guild.voice_client

    def is_active(self, gid: int) -> bool:

        voice = self.get_voice(gid)

        return voice is not None and voice.is_playing()

    async def disconnect(self, gid: int) -> None:

        voice = self.get_voice(gid)

        if voice:
            await voice.disconnect()

    def play(self, gid: int, source: str, on_finish) -> bool:

        voice = self.get_voice(gid)

        if voice is None or not voice.is_connected():
            return False

        if voice.is_playing():
            return False

        loop = asyncio.get_running_loop()
        audio = discord.FFmpegOpusAudio(source)

        def after(error):
            if error:
                logger.error("재생 오류: %s", error)

            future = asyncio.run_coroutine_threadsafe(
                on_finish(gid),
                loop
            )

            def check_result(future):
                try:
                    future.result()
                except Exception:
                    logger.exception("종료 콜백 오류")

            future.add_done_callback(check_result)

        try:
            voice.play(audio, after=after)
        except Exception:
            audio.cleanup()
            raise

        return True
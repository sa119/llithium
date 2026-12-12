import yt_dlp
import asyncio
import models
import logging

YDL_S_OPTIONS = {
    'extract_flat': True,
    'noplaylist': True,
    'default_search': 'ytsearch',   
    'quiet': True
}

url_word = "https://"
logger = logging.getLogger(__name__)

async def search_word(word: str) -> list | bool:

    if word.startswith(url_word):
        return False

    def fetch_youtube_results():
        with yt_dlp.YoutubeDL(YDL_S_OPTIONS) as ydl:
            return ydl.extract_info(f"ytsearch5:{word}", download=False)

    try:
        info = await asyncio.to_thread(fetch_youtube_results)
        entries = info.get('entries', []) if info else []
    
        if not entries:
            return False

        return entries
    except Exception:
        logger.exception("검색 실패")
        return False

async def url_search(word: str) -> dict | bool:

    def fetch_info_url():
        with yt_dlp.YoutubeDL(YDL_S_OPTIONS) as ydl:
            return ydl.extract_info(word, download=False)

    try:
        info = await asyncio.to_thread(fetch_info_url)
        return info
    
    except Exception:
        logger.exception("링크 패치 실패")
        return False
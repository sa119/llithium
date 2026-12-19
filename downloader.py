import yt_dlp
from yt_dlp.utils import DownloadError
import asyncio
import models
import os

YDL_OPTIONS = {
    "format": "bestaudio",
    "noplaylist": True,
    "quiet": True,
    "sleep_interval_requests": 1.5,
    "sleep_interval": 5,
    "paths": {
        "home": "/mnt/music",
        "temp": "/mnt/music",
    },
    "outtmpl": "%(id)s.%(ext)s",
    "max_sleep_interval": 10
}

YDL_F_OPTIONS = {
    "format": "bestaudio",
    "noplaylist": True,
    "quiet": True,
    "sleep_interval_requests": 1.5,
    "sleep_interval": 5,
    "paths": {
        "home": "/mnt/music",
        "temp": "/mnt/music",
    },
    "outtmpl": "%(id)s.%(ext)s",
    "max_sleep_interval": 10
}


async def yt_download(url: models.Track) -> bool:

    try:
        def downlo(url: models.Track):
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                ydl.download(url.web_url)

        await asyncio.to_thread(downlo, url)
        return True
    
    except DownloadError:
        return
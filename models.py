from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Track:
    id: str
    title: str
    web_url: str
    vid: str
    duration: int | None
    uploader: str | None
    thumbnail: str | None
    guild_id: int
    user_id: int
    time: int

@dataclass(frozen=True, slots=True)
class Dashboard:
    msg_id: str
    chan_id: str
    gid: str
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Track:
    id: str
    title: str
    web_url: str
    duration: int | None
    uploader: str | None
    thumbnail: str | None
    guild_id: int
    user_id: int
    time: int

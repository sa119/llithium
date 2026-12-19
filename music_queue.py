import models
import music_service

class Queue:
    def __init__(self):

        self.queue: dict[int, list[models.Track]] = {}
        self.current_song: dict[int, models.Track] = {}
        self.playlist_buffer: dict[int, dict[int, list[models.Track]]] = {}

    async def add_track(self, gid: int, track: models.Track):

        self.queue.setdefault(gid, []).append(track)

    def add_playlist(self, gid: int, uid: int, tracks: list[models.Track]) -> None:

        self.playlist_buffer.setdefault(gid, {}).setdefault(uid, []).extend(tracks)

    def buffer_logic(self, gid: int):

        buffer = self.playlist_buffer.get(gid)

        if not buffer:
            return None

        uid = next(iter(buffer))
        tracks = buffer.pop(uid)

        track = tracks.pop(0)

        if tracks:
            buffer[uid] = tracks

        if not buffer:
            self.playlist_buffer.pop(gid, None)

        return track

    def next_track(self, gid: int) -> models.Track | None:

        if self.queue.get(gid):
            self.current_song[gid] = self.queue[gid].pop(0)
            return self.current_song[gid]

        track = self.pop_playlist(gid)

        if track is not None:
            self.current_song[gid] = track
            return track
        
        self.current_song.pop(gid, None)

        return None

    def remove_user_tracks(self, guild_id: int, user_id: int) -> None:

        if guild_id in self.queue:
            self.queue[guild_id] = [
                track for track in self.queue[guild_id]
                if track.user_id != user_id
            ]

    def get_queue(self, gid: int) -> list[models.Track]:

        return self.queue.get(gid, []).copy()

    def clear_queue(self, gid: int) -> None:

        self.queue.pop(gid, None)

    def clear_playlist(self, gid: int) -> None:

        self.playlist_buffer.pop(gid, None)

    def clear_all(self, gid: int) -> None:
        
        self.queue.pop(gid, None)
        self.playlist_buffer.pop(gid, None)
        self.current_song.pop(gid, None)

    def get_queue_size(self, gid: int) -> int:

        return len(self.queue.get(gid, []))
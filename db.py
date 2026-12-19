import aiosqlite
import models

class DB:
    def __init__(self, path):

        self.db = None
        self.path = path

    async def connect(self):

        self.db = aiosqlite.connect(self.path)

    async def get_dashboard(self, gid: int) -> models.Dashboard | None:
        try:

            async with self.db.execute(
                "SELECT chan_id, msg_id FROM dashboard WHERE gid = ?",
                (gid,)
            ) as cursor:
                data = await cursor.fetchone()

            if data is not None:
                chan, msg = data

            return models.Dashboard(msg_id=msg, chan_id=chan, gid=gid)

        except Exception:
            return False

    async def update_dashboard(self, dash: models.Dashboard) -> bool:
        try:
            await self.db.execute(
                """UPDATE dashboard
                SET chan_id = ?, msg_id = ?
                WHERE gid = ?""",
                (dash.chan_id, dash.msg_id, dash.gid)
            )

            await self.db.commit()

        except Exception:
            return False
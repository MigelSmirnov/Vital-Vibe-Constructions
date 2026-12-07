"""Private per-owner fixed-price drafts stored in SQLite."""
from contextlib import closing
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from presupro_public.models import FixedDraft, FixedLine


class DraftRepository:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS fixed_drafts (
                owner TEXT NOT NULL, id TEXT NOT NULL, expires_at INTEGER NOT NULL,
                revision INTEGER NOT NULL, zones TEXT NOT NULL, PRIMARY KEY(owner, id))""")

    def create(self, owner: str, zones: list[list[FixedLine]], *, expires_at: int) -> str:
        """Trusted service input: resolved line snapshots and server-assigned expiry."""
        draft_id = uuid4().hex
        payload = [[[str(line.quantity), None if line.net_unit_price is None else str(line.net_unit_price)]
                    for line in zone] for zone in zones]
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("INSERT INTO fixed_drafts VALUES (?, ?, ?, 1, ?)",
                       (owner, draft_id, expires_at, json.dumps(payload)))
        return draft_id

    def load_active(self, owner: str, draft_id: str) -> FixedDraft | None:
        with closing(sqlite3.connect(self.database)) as db:
            row = db.execute("""SELECT revision, zones FROM fixed_drafts
                WHERE owner = ? AND id = ? AND expires_at > unixepoch()""",
                             (owner, draft_id)).fetchone()
        if row is None:
            return None
        return FixedDraft(row[0], [[FixedLine(Decimal(q), None if p is None else Decimal(p))
                                    for q, p in zone] for zone in json.loads(row[1])])

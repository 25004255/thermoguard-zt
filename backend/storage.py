"""Append-only simulated control audit."""

import json
import sqlite3
from contextlib import closing


class Audit:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS transitions (
            id INTEGER PRIMARY KEY, run TEXT, charger TEXT, policy TEXT,
            tick INTEGER, state TEXT, record TEXT,
            UNIQUE(run,charger,policy,tick,state))""")
            db.execute("CREATE INDEX IF NOT EXISTS recent ON transitions(run,id)")

    def save(self, events):
        if not events:
            return
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany(
                """INSERT OR IGNORE INTO transitions
                (run,charger,policy,tick,state,record) VALUES(?,?,?,?,?,?)""",
                [
                    (
                        e["run_id"],
                        e["charger_id"],
                        e["policy"],
                        e["tick"],
                        e["state"],
                        json.dumps(e, allow_nan=False),
                    )
                    for e in events
                ],
            )

    def page(self, run, limit, offset):
        with closing(sqlite3.connect(self.path)) as db:
            return [
                json.loads(row[0])
                for row in db.execute(
                    "SELECT record FROM transitions WHERE run=? ORDER BY id DESC LIMIT ? OFFSET ?",
                    (run, limit, offset),
                )
            ]

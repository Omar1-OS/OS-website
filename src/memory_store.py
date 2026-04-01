from __future__ import annotations

import re
import sqlite3
from typing import Any

import requests
from bs4 import BeautifulSoup


class KnowledgeStore:
    def __init__(self, db_path: str = "knowledge.db") -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self._init_db()

    def _init_db(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                chunk TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_knowledge_url ON knowledge(url)"
        )
        self.conn.commit()

    def ingest_url(self, url: str, chunk_size: int = 700) -> int:
        response = requests.get(url, timeout=12)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()

        chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
        rows = [(url, c) for c in chunks if c]
        self.conn.executemany("INSERT INTO knowledge(url, chunk) VALUES (?, ?)", rows)
        self.conn.commit()
        return len(rows)

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        like = f"%{query}%"
        cur = self.conn.execute(
            "SELECT id, url, chunk FROM knowledge WHERE chunk LIKE ? LIMIT ?",
            (like, limit),
        )
        result = []
        for row in cur.fetchall():
            result.append({"id": row[0], "url": row[1], "chunk": row[2]})
        return result

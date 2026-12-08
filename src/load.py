from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "vivienda.db"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS indicators (
    indicator   TEXT    NOT NULL,
    period      TEXT    NOT NULL,
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    value       INTEGER NOT NULL,
    ingested_at TEXT    NOT NULL,
    UNIQUE (indicator, period)
);
"""

INSERT_ROW = """
INSERT OR IGNORE INTO indicators
    (indicator, period, year, month, value, ingested_at)
VALUES
    (:indicator, :period, :year, :month, :value, :ingested_at);
"""


def load(indicator: str, rows: list[dict]) -> int:
    """Insert one indicator's monthly rows idempotently. Returns how many were new.

    UNIQUE(indicator, period) lets several indicators share the table without
    colliding: 'ventas' and 'hipotecas' both have a 2026-09 row, but they differ
    in the indicator column, so both are stored.
    """
    tagged = [{**row, "indicator": indicator} for row in rows]
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(CREATE_TABLE)
        before = conn.total_changes
        conn.executemany(INSERT_ROW, tagged)
        inserted = conn.total_changes - before
    return inserted


if __name__ == "__main__":
    from extract import INDICATORS, fetch_series
    from transform import transform

    cfg = INDICATORS["ventas"]
    n = load("ventas", transform(fetch_series(cfg["table"], cfg["series"])))
    print(f"Filas nuevas insertadas: {n}")
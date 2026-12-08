from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "vivienda.db"


def read_indicator(conn: sqlite3.Connection, indicator: str) -> list[tuple[str, int]]:
    """Return (period, value) for one indicator, oldest first."""
    return conn.execute(
        "SELECT period, value FROM indicators WHERE indicator = ? ORDER BY period",
        (indicator,),
    ).fetchall()


def yoy_change_pct(rows: list[tuple[str, int]]) -> float:
    """Year-over-year change %: last 12 months vs the 12 before."""
    last_12 = sum(v for _, v in rows[-12:])
    prev_12 = sum(v for _, v in rows[-24:-12])
    return (last_12 / prev_12 - 1) * 100


def month_pct(current: int | None, year_ago: int | None) -> str:
    """One month's year-over-year change as text, or 'n/a' if data is missing."""
    if current is None or year_ago is None or year_ago == 0:
        return "    n/a"
    return f"{(current / year_ago - 1) * 100:+6.1f}%"


if __name__ == "__main__":
    with sqlite3.connect(DB_PATH) as conn:
        ventas = read_indicator(conn, "ventas")
        hipotecas = read_indicator(conn, "hipotecas")

    v = dict(ventas)
    h = dict(hipotecas)

    print("PANEL VIVIENDA MADRID")
    print(f"  Compraventas (12m vs 12m previos): {yoy_change_pct(ventas):+.1f}%")
    print(f"  Hipotecas    (12m vs 12m previos): {yoy_change_pct(hipotecas):+.1f}%   <- indicador adelantado")
    print()
    print("Variacion interanual por mes (vs el mismo mes del ano anterior):")
    print("  mes        ventas    hipotecas")
    for period, _ in ventas[-6:]:
        year, month = period.split("-")
        year_ago = f"{int(year) - 1}-{month}"
        print(f"  {period}   {month_pct(v.get(period), v.get(year_ago))}   {month_pct(h.get(period), h.get(year_ago))}")
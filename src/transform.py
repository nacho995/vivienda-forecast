from __future__ import annotations

from datetime import datetime, timezone


def transform(points: list[dict]) -> list[dict]:
    """Turn raw INE data points into clean monthly rows.

    Each input point has Anyo (year), FK_Periodo (month 1-12) and Valor.
    Output: one tidy row per month with a sortable 'period' key (YYYY-MM) and
    the figure as an integer under 'value'. Input order does not matter: each
    row carries its own period.
    """
    ingested_at = datetime.now(timezone.utc).isoformat()

    rows: list[dict] = []
    for point in points:
        year = point["Anyo"]
        month = point["FK_Periodo"]
        rows.append(
            {
                "period": f"{year}-{month:02d}",
                "year": year,
                "month": month,
                "value": int(point["Valor"]),
                "ingested_at": ingested_at,
            }
        )
    return rows


if __name__ == "__main__":
    from extract import INDICATORS, fetch_series

    cfg = INDICATORS["ventas"]
    rows = transform(fetch_series(cfg["table"], cfg["series"]))
    print(f"Filas: {len(rows)}")
    print("Ejemplo:", rows[0])
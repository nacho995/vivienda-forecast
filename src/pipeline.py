from __future__ import annotations

from extract import INDICATORS, fetch_series
from load import load
from transform import transform


def run() -> None:
    for key, cfg in INDICATORS.items():
        points = fetch_series(cfg["table"], cfg["series"])
        rows = transform(points)
        inserted = load(key, rows)
        print(f"{key}: {len(rows)} meses procesados, {inserted} nuevos.")


if __name__ == "__main__":
    run()
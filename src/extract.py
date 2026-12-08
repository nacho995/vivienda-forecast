import requests

BASE_URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA"

# Each indicator we track: a label, the INE table id, and the exact series name
# inside that table. Adding a new indicator later is just one more entry here.
INDICATORS = {
    "ventas": {
        "table": 6150,
        "series": "Madrid. General. Compraventa. Número.",
    },
    "hipotecas": {
        "table": 76316,
        "series": "Viviendas. Madrid, Comunidad de. Número de hipotecas. Base nueva. Mensual.",
    },
}


def fetch_series(table: int, series: str) -> list[dict]:
    """Fetch the monthly history of one INE series by table id and series name.

    Returns the raw data points (oldest first). Raises if the series is not
    found in the table.
    """
    response = requests.get(f"{BASE_URL}/{table}", params={"nult": 120}, timeout=10)
    response.raise_for_status()
    for item in response.json():
        if item["Nombre"].strip() == series:
            return item["Data"]
    raise ValueError(f"No encontre la serie '{series}' en la tabla {table}")


if __name__ == "__main__":
      for key, cfg in INDICATORS.items():
          points = fetch_series(cfg["table"], cfg["series"])
          # Don't trust the order the INE sends: pick the newest point by date.
          newest = max(points, key=lambda p: (p["Anyo"], p["FK_Periodo"]))
          print(f"{key}: {len(points)} puntos, mas reciente "
                f"{newest['Anyo']}-{newest['FK_Periodo']:02d} = {newest['Valor']:.0f}")
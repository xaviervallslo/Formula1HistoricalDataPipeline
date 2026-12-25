"""Descarga los resultados de formula1.com (1950 - hoy) y los guarda en data/raw/F1.xlsx.

Uso:  python src/extraer.py [--desde 1950] [--hasta 2025]
"""
from __future__ import annotations

import argparse
import time
from datetime import datetime
from io import StringIO
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

SALIDA = Path(__file__).resolve().parents[1] / "data" / "raw" / "F1.xlsx"
URL = "https://www.formula1.com/en/results/{anio}/{ruta}"
HOJAS = {
    "Racers": "races", "Drivers": "drivers", "Teams": "team",
    "FastLaps": "awards/fastest-laps", "Pole": "awards/pole-positions",
    "FastPit": "awards/fastest-pit-stops",
}
PRIMER_ANIO = {"Teams": 1958, "FastPit": 2016}


def sesion() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    s.mount("https://", HTTPAdapter(max_retries=Retry(
        total=4, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))))
    return s


def normalizar(df: pd.DataFrame, hoja: str, anio: int) -> pd.DataFrame:
    """Quita el texto de las banderas y separa el código de tres letras del piloto."""
    df = df.rename(columns=lambda c: str(c).strip())
    for col in df.select_dtypes(exclude="number"):
        df[col] = df[col].map(lambda v: v.strip() if isinstance(v, str) else v)
    if "Grand Prix" in df:
        df["Grand Prix"] = df["Grand Prix"].str.replace("Flag of ", "", regex=False)
    col = "Driver" if hoja == "Drivers" else "Winner"
    if col in df and hoja != "FastPit":
        df.insert(df.columns.get_loc(col) + 1, f"{col}Code", df[col].str.extract(r"([A-Z]{3})$")[0])
        df[col] = df[col].str.replace(r"[A-Z]{3}$", "", regex=True).str.strip()
    if hoja == "FastPit":
        df = df[df["Time"].astype(str).str.endswith("s")]
    return df.assign(Year=anio)


def descargar(s: requests.Session, hoja: str, anios: range, pausa: float) -> pd.DataFrame:
    tablas = []
    for anio in anios:
        if anio < PRIMER_ANIO.get(hoja, 0):
            continue
        r = s.get(URL.format(anio=anio, ruta=HOJAS[hoja]), timeout=30)
        r.raise_for_status()
        try:
            tablas.append(normalizar(pd.read_html(StringIO(r.text))[0], hoja, anio))
        except ValueError:
            print(f"  aviso: {hoja} {anio} no tiene tabla")
        time.sleep(pausa)
    if not tablas:
        raise SystemExit(f"No se ha podido leer ninguna tabla de {hoja}: revisa si la web ha cambiado")
    return pd.concat(tablas, ignore_index=True)


def main() -> None:
    hoy = datetime.now()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--desde", type=int, default=1950)
    p.add_argument("--hasta", type=int, default=hoy.year if hoy.month >= 4 else hoy.year - 1)
    p.add_argument("--pausa", type=float, default=0.3, help="segundos entre peticiones")
    a = p.parse_args()

    s, hojas = sesion(), {}
    for hoja in HOJAS:
        print(f"Descargando {hoja}...")
        hojas[hoja] = descargar(s, hoja, range(a.desde, a.hasta + 1), a.pausa)
    # Se escribe al final: si algo falla a medias, no se pierde el Excel anterior
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(SALIDA) as w:
        for hoja, df in hojas.items():
            df.to_excel(w, sheet_name=hoja, index=False)
    print(f"Guardado en {SALIDA}")


if __name__ == "__main__":
    main()

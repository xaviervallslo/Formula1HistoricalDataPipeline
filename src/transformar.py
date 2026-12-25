"""Limpia data/raw/F1.xlsx y genera el modelo en estrella (CSV) que lee Power BI.

Uso:  python src/transformar.py
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from catalogos import (NACIONALIDADES, PAIS_POR_GP, PAIS_POR_GP_Y_ANIO, PAISES_SEDE,
                       escuderia)

RAIZ = Path(__file__).resolve().parents[1]
ORIGEN = RAIZ / "data" / "raw" / "F1.xlsx"
DESTINO = RAIZ / "data" / "processed"
MESES = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), start=1)}


def pais_sede(texto: str, anio: int) -> str:
    """País donde se corrió. Admite los dos formatos que ha usado la web:
    el nombre del Gran Premio ('Pescara') y el país pegado a la prueba ('ItalyEmilia-Romagna').
    """
    texto = str(texto).strip().replace("Caesar’s", "Caesar's")
    if (texto, anio) in PAIS_POR_GP_Y_ANIO:
        return PAIS_POR_GP_Y_ANIO[texto, anio]
    if texto in PAIS_POR_GP:
        return PAIS_POR_GP[texto]
    for pais in sorted(PAISES_SEDE, key=len, reverse=True):
        if texto.startswith(pais):
            return pais
    raise ValueError(f"Gran Premio desconocido: {texto!r} ({anio}). Añádelo a catalogos.PAIS_POR_GP")


def paises(df: pd.DataFrame) -> list[str]:
    return [pais_sede(gp, anio) for gp, anio in zip(df["Grand Prix"], df["Year"])]


def fechas(df: pd.DataFrame) -> pd.Series:
    """Admite '21 Nov' y 'Nov 21'."""
    dia = df["Date"].str.extract(r"(\d{1,2})")[0].astype(int)
    mes = df["Date"].str.extract(r"([A-Za-z]{3})")[0].map(MESES)
    return pd.to_datetime(dict(year=df["Year"], month=mes, day=dia))


def limpiar_piloto(nombre: str) -> str:
    nombre = re.sub(r"\s+", " ", str(nombre).replace("\xa0", " ")).strip()
    return re.sub(r"(O'C|[A-Z]{3})$", "", nombre).strip()


def limpiar_equipo(nombre) -> str:
    """Power BI no distingue mayúsculas en las claves: 'Mclaren BRM' y 'McLaren BRM' son la misma."""
    if pd.isna(nombre):
        return "Sin equipo"
    return re.sub(r"\s+", " ", str(nombre).replace("\xa0", " ")).strip().replace("Mclaren", "McLaren")


def segundos(tiempo) -> float | None:
    """'1:23.456' o '2:13:23.600' -> segundos."""
    if pd.isna(tiempo):
        return None
    try:
        total = 0.0
        for parte in str(tiempo).rstrip("s").split(":"):
            total = total * 60 + float(parte)
        return round(total, 3)
    except ValueError:
        return None


def preparar_carreras(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["pais"] = paises(df)
    df["piloto"] = df["Winner"].map(limpiar_piloto)
    df["fecha"] = fechas(df)
    # Dos filas con la misma fecha y país son UNA carrera con victoria compartida
    df["ronda"] = df.groupby("Year")["fecha"].rank("dense").astype(int)
    df["id_carrera"] = df["Year"] * 100 + df["ronda"]
    df["compartida"] = df.duplicated("id_carrera", keep=False).astype(int)
    return df


def casar_premio(carreras: pd.DataFrame, premio: pd.DataFrame, nombre: str) -> pd.DataFrame:
    """Asigna id_carrera a las poles y vueltas rápidas, que vienen sin fecha.

    Se casan por temporada, país y orden de aparición dentro del año.
    """
    unicas = carreras.drop_duplicates("id_carrera")[["id_carrera", "Year", "pais"]].copy()
    unicas["n"] = unicas.groupby(["Year", "pais"]).cumcount()
    p = premio.copy()
    p["pais"] = paises(p)
    p[nombre] = p["Winner"].map(limpiar_piloto)
    p = p.drop_duplicates(["Year", "pais", "Time", nombre]) if nombre == "vuelta_rapida" else p
    p["n"] = p.groupby(["Year", "pais"]).cumcount()
    return unicas.merge(p[["Year", "pais", "n", nombre]], how="left",
                        on=["Year", "pais", "n"])[["id_carrera", nombre]]


def construir(hojas: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    carreras = preparar_carreras(hojas["Racers"])
    for hoja, col in (("Pole", "pole"), ("FastLaps", "vuelta_rapida")):
        carreras = carreras.merge(casar_premio(carreras, hojas[hoja], col), on="id_carrera", how="left")

    fact_carreras = pd.DataFrame({
        "id_carrera": carreras["id_carrera"], "anio": carreras["Year"], "ronda": carreras["ronda"],
        "fecha": carreras["fecha"].dt.strftime("%Y-%m-%d"), "pais_sede": carreras["pais"].map(lambda p: PAISES_SEDE[p][0]),
        "ganador": carreras["piloto"], "equipo": carreras["Team"].map(limpiar_equipo),
        "pole": carreras["pole"], "vuelta_rapida": carreras["vuelta_rapida"],
        "vueltas": carreras["Laps"].astype("Int64"), "tiempo": carreras["Time"],
        "victoria_compartida": carreras["compartida"],
    }).sort_values(["id_carrera", "vueltas"])

    d = hojas["Drivers"].copy()
    d["piloto"] = d["Driver"].map(limpiar_piloto)
    fact_pilotos = pd.DataFrame({
        "anio": d["Year"], "posicion": pd.to_numeric(d["Pos."], errors="coerce").astype("Int64"),
        "piloto": d["piloto"], "equipo": d["Team"].map(limpiar_equipo), "puntos": d["Pts."]})

    t = hojas["Teams"].copy()
    fact_equipos = pd.DataFrame({
        "anio": t["Year"], "posicion": pd.to_numeric(t["Pos."], errors="coerce").astype("Int64"),
        "equipo": t["Team"].map(limpiar_equipo), "puntos": t["Pts."]})

    b = hojas["FastPit"].copy()
    b = b[b["Year"] >= 2017]  # de 2016 la fuente solo tiene una carrera
    fact_pits = pd.DataFrame({
        "anio": b["Year"], "pais_sede": [PAISES_SEDE[p][0] for p in paises(b)],
        "equipo": b["Winner"].map(limpiar_equipo), "segundos": b["Time"].map(segundos)})

    # Dimensiones. Un piloto con dos nacionalidades (Doornbos) se queda con la última.
    ultimo = d.sort_values("Year").groupby("piloto").agg(
        codigo=("DriverCode", "last"), cod_pais=("Nationality", "last"),
        debut=("Year", "min"), ultima=("Year", "max"))
    otros = set(fact_carreras[["ganador", "pole", "vuelta_rapida"]].stack().dropna()) - set(ultimo.index)
    dim_piloto = pd.concat([ultimo.reset_index(), pd.DataFrame({"piloto": sorted(otros)})])
    dim_piloto["nacionalidad"] = dim_piloto["cod_pais"].map(NACIONALIDADES).fillna("Desconocida")
    dim_piloto = dim_piloto[["piloto", "codigo", "nacionalidad", "debut", "ultima"]].astype(
        {"debut": "Int64", "ultima": "Int64"}).sort_values("piloto")

    equipos = sorted(set(fact_carreras["equipo"]) | set(fact_pilotos["equipo"])
                     | set(fact_equipos["equipo"]) | set(fact_pits["equipo"]))
    dim_equipo = pd.DataFrame({"equipo": equipos})
    dim_equipo["escuderia"] = dim_equipo["equipo"].map(
        lambda e: e if e == "Sin equipo" else escuderia(e))

    anios = sorted(fact_carreras["anio"].unique())
    dim_temporada = pd.DataFrame({"anio": anios, "decada": [f"{a // 10 * 10}s" for a in anios]})
    usados = set(fact_carreras["pais_sede"])
    dim_sede = pd.DataFrame([v for v in PAISES_SEDE.values() if v[0] in usados],
                            columns=["pais_sede", "latitud", "longitud"]).sort_values("pais_sede")

    return {"dim_temporada": dim_temporada, "dim_piloto": dim_piloto, "dim_equipo": dim_equipo,
            "dim_sede": dim_sede, "fact_carreras": fact_carreras,
            "fact_mundial_pilotos": fact_pilotos, "fact_mundial_equipos": fact_equipos,
            "fact_pitstops": fact_pits}


def main() -> None:
    tablas = construir(pd.read_excel(ORIGEN, sheet_name=None))
    DESTINO.mkdir(parents=True, exist_ok=True)
    for nombre, df in tablas.items():
        df.to_csv(DESTINO / f"{nombre}.csv", index=False, encoding="utf-8", lineterminator="\n")
        print(f"{nombre:<22}{len(df):>6} filas")


if __name__ == "__main__":
    main()

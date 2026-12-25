import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from catalogos import escuderia  # noqa: E402
from extraer import normalizar  # noqa: E402
from transformar import ORIGEN, construir, fechas, limpiar_piloto, pais_sede, segundos  # noqa: E402


@pytest.fixture(scope="module")
def t():
    return construir(pd.read_excel(ORIGEN, sheet_name=None))


def test_victorias_compartidas_no_duplican_carreras(t):
    c = t["fact_carreras"]
    compartidas = c[c.victoria_compartida == 1]
    assert sorted(compartidas.anio.unique()) == [1951, 1956, 1957]
    assert len(c) - c.id_carrera.nunique() == 3


def test_claves_unicas_y_sin_huerfanos(t):
    c = t["fact_carreras"]
    for dim, clave in (("dim_piloto", "piloto"), ("dim_equipo", "equipo"),
                       ("dim_sede", "pais_sede"), ("dim_temporada", "anio")):
        # Power BI compara textos sin distinguir mayúsculas
        assert t[dim][clave].astype(str).str.lower().is_unique and t[dim][clave].notna().all()
    pilotos = set(t["dim_piloto"].piloto)
    for col in ("ganador", "pole", "vuelta_rapida"):
        assert set(c[col].dropna()) <= pilotos
    assert set(t["fact_mundial_pilotos"].piloto) <= pilotos


def test_un_campeon_por_temporada(t):
    m = t["fact_mundial_pilotos"]
    assert (m[m.posicion == 1].groupby("anio").size() == 1).all()
    assert m[m.posicion == 1].anio.nunique() == m.anio.nunique()


def test_toda_carrera_tiene_pole(t):
    assert t["fact_carreras"].pole.notna().all()


@pytest.mark.parametrize("entrada,salida", [
    ("McLaren Honda", "McLaren"), ("Mclaren BRM", "McLaren"), ("RBR Renault", "Red Bull"),
    ("Mercedes-Benz", "Mercedes"), ("STR Ferrari", "Toro Rosso"), ("RB Honda RBPT", "Racing Bulls"),
    ("Frank Williams Racing Cars/Williams", "Williams"), ("Lotus Climax", "Lotus")])
def test_escuderia(entrada, salida):
    assert escuderia(entrada) == salida


def test_textos():
    assert pais_sede("ItalyEmilia-Romagna", 2020) == "Italy"
    assert pais_sede("Pescara", 1957) == "Italy"
    assert pais_sede("Europe", 1997) == "Spain" and pais_sede("Switzerland", 1982) == "France"
    assert limpiar_piloto("Lewis HamiltonHAM") == "Lewis Hamilton"
    assert limpiar_piloto("Brian\xa0Henton") == "Brian Henton"
    assert segundos("1:23.456") == 83.456 and segundos("2.09s") == 2.09


def test_normalizar_tabla_web():
    web = pd.DataFrame({"Grand Prix": ["Flag of ItalyItaly"], "Winner": ["Lando NorrisNOR"], "Time": ["1:20.1"]})
    fila = normalizar(web, "Racers", 2025).iloc[0]
    assert (fila["Grand Prix"], fila["Winner"], fila["WinnerCode"], fila["Year"]) == ("ItalyItaly", "Lando Norris", "NOR", 2025)


def test_fechas_en_los_dos_formatos():
    df = pd.DataFrame({"Date": ["21 Nov", "Nov 21"], "Year": [2025, 2025]})
    assert (fechas(df) == pd.Timestamp("2025-11-21")).all()

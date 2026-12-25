# 🏎️ Formula 1 Historical Data Pipeline & Power BI Dashboard

Proyecto de extracción, limpieza y análisis de datos históricos de la Fórmula 1 (1950 – 2026), obtenidos directamente de formula1.com, con un dashboard interactivo construido en Power BI.

![Portada](docs/0_portada.jpg)

## 📋 Descripción

Este proyecto realiza web scraping de los resultados oficiales de Fórmula 1 (carreras, pilotos, equipos, poles, vueltas rápidas y pit stops), limpia y normaliza los datos con pandas, los organiza en un modelo en estrella y los analiza en Power BI con medidas DAX.

El resultado cubre 77 temporadas: 1.172 carreras, 116 pilotos ganadores y 37 escuderías ganadoras.

## ✅ Estado del proyecto

- ✅ Scraping de carreras, pilotos, equipos, poles, vueltas rápidas y pit stops (`src/extraer.py`)
- ✅ Limpieza, normalización y modelo en estrella (`src/transformar.py`)
- ✅ Pruebas de calidad de los datos (`tests/`)
- ✅ Automatización en Windows (`actualizar.bat`)
- ✅ Dashboard de Power BI terminado: 8 páginas y 52 medidas DAX (`powerbi/F1_Historia.pbix`)

## 📈 Qué se puede ver en el dashboard

| Página | Pregunta que responde |
|---|---|
| Resumen | ¿Cuánto ha crecido el Mundial y quién ha ganado más? |
| Pilotos | ¿Quién tiene más títulos, victorias, poles y vueltas rápidas? |
| Escuderías | ¿Quién ha dominado cada década? |
| Temporada | ¿Cómo quedó un año concreto, carrera a carrera? |
| Duelo | ¿Quién fue mejor? Compara la carrera de dos pilotos |
| Sedes | ¿Dónde se ha corrido más? |
| Análisis | ¿Cuánto pesa la pole? ¿Hay hoy más o menos competencia? |

La octava página es la portada, con accesos a las demás.

![Duelo](docs/7_duelo.jpg)

<details>
<summary><b>Ver las demás páginas</b></summary>

![Resumen](docs/1_resumen.jpg)
![Pilotos](docs/2_pilotos.jpg)
![Escuderías](docs/3_escuderias.jpg)
![Temporada](docs/4_temporada.jpg)
![Sedes](docs/5_sedes.jpg)
![Análisis](docs/6_analisis.jpg)

</details>

## 💡 Conclusiones

- **La pole pesa más que nunca:** se ganó desde ella el 28 % de las carreras en los 80 y el 56 % en los 2020.
- **1982 fue el año más abierto:** 11 ganadores distintos en 16 carreras.
- **2023 fue el más dominado:** Max Verstappen ganó 19 de 22 (86 %).
- **Cinco escuderías** (Ferrari, McLaren, Mercedes, Red Bull y Williams) suman el 72 % de las victorias.

## 📂 Estructura del repositorio

```
data/raw/         Excel original descargado (F1.xlsx)
data/processed/   CSV del modelo en estrella
docs/             capturas del dashboard
powerbi/          informe (.pbix) y plantilla sin datos (.pbit)
src/              scraping, limpieza y catálogos en Python
tests/            pruebas de calidad de los datos
actualizar.bat    actualiza los datos con un doble clic
```

## 🛠️ Tecnologías utilizadas

- Python 3.12
- requests y lxml: peticiones HTTP y lectura de las tablas web
- pandas y openpyxl: limpieza, transformación y Excel
- pytest: pruebas de calidad de los datos
- Power BI y DAX: modelo, medidas y dashboard
- Archivo `.bat`: automatización en Windows

## 🚀 Cómo ejecutarlo

**Ver el dashboard.** Abre `powerbi/F1_Historia.pbix` con [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (gratuito, Windows). Ya lleva los datos dentro: no hace falta ejecutar Python.

**Conectarlo a tu copia de los datos.** Abre `powerbi/F1_Historia_plantilla.pbit`, escribe en `RutaDatos` la ruta de tu carpeta `data\processed\`, terminada en `\`, y pulsa **Cargar**.

**Actualizar los datos.** En Windows, haz doble clic en `actualizar.bat`. O paso a paso:

```bash
pip install -r requirements.txt
python src/extraer.py        # descarga de formula1.com a data/raw/F1.xlsx
python src/transformar.py    # genera los CSV de data/processed
python -m pytest             # comprueba la calidad de los datos
```

Después, pulsa **Actualizar** en Power BI, con el informe conectado a tu carpeta.

## 📊 Datos disponibles

| Tabla | Contenido |
|---|---|
| `fact_carreras` | Fecha, sede, ganador, equipo, pole, vuelta rápida, vueltas y tiempo de cada carrera |
| `fact_mundial_pilotos` | Posición, equipo y puntos de cada piloto por temporada |
| `fact_mundial_equipos` | Posición y puntos de cada equipo por temporada (desde 1958) |
| `fact_pitstops` | La parada más rápida de cada carrera (desde 2017) |
| `dim_piloto` | Código, nacionalidad, primera y última temporada |
| `dim_equipo` | Nombre original del equipo y escudería a la que pertenece |
| `dim_sede` | País donde se corrió y coordenadas |
| `dim_temporada` | Año y década |

## 🧩 Modelo de datos

```mermaid
erDiagram
    Temporadas ||--o{ Carreras : ""
    Pilotos ||--o{ Carreras : "ganador, pole, vuelta rápida"
    Escuderias ||--o{ Carreras : ""
    Sedes ||--o{ Carreras : ""
    Temporadas ||--o{ MundialPilotos : ""
    Pilotos ||--o{ MundialPilotos : ""
    Escuderias ||--o{ MundialPilotos : ""
    Temporadas ||--o{ MundialEquipos : ""
    Escuderias ||--o{ MundialEquipos : ""
    Temporadas ||--o{ PitStops : ""
    Escuderias ||--o{ PitStops : ""
    Sedes ||--o{ PitStops : ""
```

- `Pilotos` se une a `Carreras` por tres caminos. Solo el del ganador está activo; las medidas de poles y vueltas rápidas activan el suyo con `USERELATIONSHIP`.
- La página Duelo usa tres tablas sin relaciones. `Piloto A` y `Piloto B` permiten filtrar por dos pilotos a la vez con `TREATAS`. `Temporada de carrera` alinea a pilotos de épocas distintas por su 1.ª, 2.ª, 3.ª temporada.
- Las conclusiones de la página Análisis son medidas DAX: cambian con el filtro de temporadas y al actualizar los datos.

## 🔍 Decisiones sobre los datos

- **1.172 carreras, no 1.175.** La fuente repite fila cuando dos pilotos compartieron coche y victoria (Francia 1951, Argentina 1956 y Gran Bretaña 1957). La carrera se cuenta una vez y la victoria se reconoce a los dos.
- **Escuderías agrupadas por nombre.** "McLaren Honda" y "McLaren Mercedes" son McLaren. Un equipo que cambió de nombre cuenta como varios (Toro Rosso, AlphaTauri y Racing Bulls). Y al revés: dos equipos distintos que usaron el mismo nombre se suman. Por eso Lotus tiene 81 victorias: 79 del equipo original y 2 del que corrió como Lotus en 2012 y 2013. También pasa con Alfa Romeo, Honda o Renault.
- **País sede, no nombre comercial.** El GP de Europa, por ejemplo, se asigna al país donde se corrió cada año.
- **Las 500 Millas de Indianápolis** de 1950 a 1960 cuentan, porque puntuaban para el Mundial.
- **El % de carreras ganadas del Duelo** divide las victorias entre las carreras celebradas en las temporadas en que el piloto figura en la clasificación, aunque se perdiera alguna. Compara mejor entre épocas que las victorias por año, porque el calendario ha pasado de 7 a más de 20 carreras.
- **Los puntos no se comparan entre épocas**, porque el sistema ha cambiado. Por eso los rankings históricos usan títulos y victorias.

## ⚠️ Nota

- El script depende de la estructura HTML de formula1.com en el momento de la ejecución. Si la web cambia su estructura, el scraping puede dejar de funcionar y requerirá ajustes.
- La fuente no da vuelta rápida en Bélgica 2021, Mónaco 2023 y Países Bajos 2023.
- Los pit stops empiezan en 2017: de 2016 la fuente solo da una carrera y se descarta.
- Michael Schumacher sale sin posición en 1997 porque fue descalificado del Mundial.
- Las coordenadas del mapa son aproximadas y por país, no por circuito.

## 📄 Licencia

Este proyecto se distribuye con fines educativos y de análisis de datos, sin ánimo de lucro, y no está afiliado a Formula 1. Los datos provienen de la web oficial de Fórmula 1 y son propiedad de sus respectivos titulares.

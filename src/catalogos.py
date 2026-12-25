"""Catálogos manuales: nombres en español, códigos y normalización de escuderías."""

# País tal como lo escribe formula1.com -> (nombre en español, latitud, longitud del país)
PAISES_SEDE = {
    "Argentina": ("Argentina", -34.6, -58.4), "Australia": ("Australia", -37.8, 145.0),
    "Austria": ("Austria", 47.2, 14.8), "Azerbaijan": ("Azerbaiyán", 40.4, 49.9),
    "Bahrain": ("Baréin", 26.0, 50.5), "Belgium": ("Bélgica", 50.4, 6.0),
    "Brazil": ("Brasil", -23.7, -46.7), "Canada": ("Canadá", 45.5, -73.5),
    "France": ("Francia", 46.9, 3.2), "Germany": ("Alemania", 50.3, 7.0),
    "Great Britain": ("Gran Bretaña", 52.1, -1.0), "Hungary": ("Hungría", 47.6, 19.2),
    "India": ("India", 28.3, 77.5), "Italy": ("Italia", 45.6, 9.3),
    "Japan": ("Japón", 34.8, 136.5), "Malaysia": ("Malasia", 2.8, 101.7),
    "Mexico": ("México", 19.4, -99.1), "Monaco": ("Mónaco", 43.7, 7.4),
    "Morocco": ("Marruecos", 33.6, -7.6), "Netherlands": ("Países Bajos", 52.4, 4.5),
    "People’s Republic of China": ("China", 31.3, 121.2), "Portugal": ("Portugal", 38.8, -9.4),
    "Qatar": ("Catar", 25.5, 51.5), "Republic of Korea": ("Corea del Sur", 34.7, 126.4),
    "Russia": ("Rusia", 43.4, 39.9), "San Marino": ("San Marino", 43.9, 12.4),
    "Saudi Arabia": ("Arabia Saudí", 21.6, 39.1), "Singapore": ("Singapur", 1.3, 103.9),
    "South Africa": ("Sudáfrica", -26.0, 28.1), "Spain": ("España", 41.6, 2.3),
    "Sweden": ("Suecia", 57.3, 13.6), "Switzerland": ("Suiza", 46.9, 7.5),
    "Türkiye": ("Turquía", 41.0, 29.4), "United Arab Emirates": ("Emiratos Árabes Unidos", 24.5, 54.6),
    "United States of America": ("Estados Unidos", 39.8, -86.2),
}

# Desde 2026 la web da el nombre del Gran Premio en lugar del país
PAIS_POR_GP = {
    "70th Anniversary": "Great Britain", "Abu Dhabi": "United Arab Emirates",
    "Barcelona-Catalunya": "Spain", "Caesar's Palace": "United States of America",
    "China": "People’s Republic of China", "Dallas": "United States of America",
    "Detroit": "United States of America", "Eifel": "Germany", "Emilia-Romagna": "Italy",
    "Indianapolis": "United States of America", "Las Vegas": "United States of America",
    "Luxembourg": "Germany", "Miami": "United States of America", "Pacific": "Japan",
    "Pescara": "Italy", "Sakhir": "Bahrain", "South Korea": "Republic of Korea",
    "Styria": "Austria", "Turkey": "Türkiye", "Tuscany": "Italy",
    "USA East": "United States of America", "USA West": "United States of America",
    "United States": "United States of America",
}
# Grandes Premios que cambiaron de país o se corrieron fuera del que les da nombre
PAIS_POR_GP_Y_ANIO = {
    **{("Europe", a): "Great Britain" for a in (1983, 1985, 1993)},
    **{("Europe", a): "Germany" for a in (1984, 1995, 1996, *range(1999, 2008))},
    **{("Europe", a): "Spain" for a in (1994, 1997, *range(2008, 2013))},
    ("Europe", 2016): "Azerbaijan", ("Switzerland", 1982): "France",
}

NACIONALIDADES = {
    "ARG": "Argentina", "AUS": "Australia", "AUT": "Austria", "BEL": "Bélgica", "BRA": "Brasil",
    "CAN": "Canadá", "CHI": "Chile", "CHN": "China", "COL": "Colombia", "DEN": "Dinamarca",
    "ESP": "España", "FIN": "Finlandia", "FRA": "Francia", "GBR": "Reino Unido", "GER": "Alemania",
    "HUN": "Hungría", "INA": "Indonesia", "IND": "India", "IRL": "Irlanda", "ITA": "Italia",
    "JPN": "Japón", "MAS": "Malasia", "MEX": "México", "MON": "Mónaco", "NED": "Países Bajos",
    "NZL": "Nueva Zelanda", "POL": "Polonia", "POR": "Portugal", "RAF": "Rusia", "RHO": "Rodesia",
    "RSA": "Sudáfrica", "RUS": "Rusia", "SUI": "Suiza", "SWE": "Suecia", "THA": "Tailandia",
    "USA": "Estados Unidos", "VEN": "Venezuela",
}

# Prefijo del nombre original -> escudería. Se prueba primero el prefijo más largo.
# Solo se unifican nombres del MISMO equipo (motores y patrocinadores); no se encadenan
# equipos que cambiaron de dueño (Toro Rosso, AlphaTauri y Racing Bulls siguen separados).
ESCUDERIAS = {
    "RBR": "Red Bull", "Red Bull": "Red Bull", "STR": "Toro Rosso", "Toro Rosso": "Toro Rosso",
    "Scuderia Toro Rosso": "Toro Rosso", "RB Honda": "Racing Bulls", "RB": "Racing Bulls",
    "Racing Bulls": "Racing Bulls", "AlphaTauri": "AlphaTauri", "Mclaren": "McLaren",
    "McLaren": "McLaren", "Mercedes": "Mercedes", "MRT": "Manor", "MF1": "Midland",
    "Kick Sauber": "Sauber", "Haas": "Haas", "Aston Martin": "Aston Martin",
    "Alfa Romeo": "Alfa Romeo", "Force India": "Force India", "Racing Point": "Racing Point",
    "Super Aguri": "Super Aguri", "Leyton House": "Leyton House", "Kurtis Kraft": "Kurtis Kraft",
    "Frank Williams": "Williams", "Iso Marlboro": "Iso Marlboro",
}


def escuderia(nombre: str) -> str:
    """'McLaren Honda' -> 'McLaren'; 'RBR Renault' -> 'Red Bull'."""
    for prefijo in sorted(ESCUDERIAS, key=len, reverse=True):
        if nombre == prefijo or nombre.startswith((prefijo + " ", prefijo + "-")):
            return ESCUDERIAS[prefijo]
    return nombre.split("/")[0].split()[0]

"""
created by Oscar Enrique Estrada García
oenriqueg@gmail.com
"""

from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd


COLUMNAS = ["CURP", "FECHA", "ID", "IMPORTE", "NOMBRE", "IMSS", "RFC"]


def extraer(ruta):
    factura = ET.parse(ruta).getroot()
    try:
        grupos = factura[4][0]
    except IndexError as exc:
        raise ValueError(f"Estructura XML inesperada en {ruta}") from exc
    filas = []
    for grupo in grupos:
        for elemento in grupo:
            campos = {k.upper(): v for k, v in elemento.attrib.items()}
            if not set(COLUMNAS).issubset(campos):
                raise ValueError(f"Faltan campos en {ruta}: {sorted(set(COLUMNAS) - campos.keys())}")
            filas.append(campos)
    tabla = pd.DataFrame(filas, columns=COLUMNAS)
    tabla["IMPORTE"] = pd.to_numeric(tabla["IMPORTE"], errors="coerce").fillna(0)
    return tabla.set_index("NOMBRE")


if __name__ == "__main__":
    for ruta in sorted(Path("xmls").iterdir()):
        if ruta.is_file() and ruta.suffix.lower() == ".xml":
            extraer(ruta).to_excel(
                f"resultado_{ruta.stem}.xlsx", sheet_name="empleados", engine="xlsxwriter"
            )

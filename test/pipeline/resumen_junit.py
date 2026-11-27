import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ETAPAS = {
    "02_unitarias": "02 Pruebas unitarias y funcionales",
    "03_integracion": "03 Pruebas de integración",
    "04_backend": "04 Pruebas de backend / API",
    "05_humo": "05 Pruebas de humo",
    "06_interfaz": "06 Pruebas de interfaz (Selenium)",
}


def contar(xml_path):
    raiz = ET.parse(xml_path).getroot()
    suites = [raiz] if raiz.tag == "testsuite" else list(raiz.iter("testsuite"))
    total = sum(int(s.get("tests", 0)) for s in suites)
    fallos = sum(int(s.get("failures", 0)) for s in suites)
    errores = sum(int(s.get("errors", 0)) for s in suites)
    omitidas = sum(int(s.get("skipped", 0)) for s in suites)
    tiempo = sum(float(s.get("time", 0)) for s in suites)
    return {"total": total, "aprobadas": total - fallos - errores - omitidas, "fallidas": fallos,
            "errores": errores, "omitidas": omitidas, "segundos": round(tiempo, 1)}


def resumen(carpeta):
    filas = []
    for nombre, titulo in ETAPAS.items():
        archivo = Path(carpeta) / f"{nombre}.xml"
        if archivo.exists():
            filas.append((titulo, archivo.name, contar(archivo)))
    return filas


def markdown(filas):
    lineas = ["| Etapa | Reporte | Total | Aprobadas | Fallidas | Errores | Omitidas | Tiempo (s) |",
              "|---|---|---|---|---|---|---|---|"]
    for titulo, archivo, c in filas:
        lineas.append(f"| {titulo} | {archivo} | {c['total']} | {c['aprobadas']} | {c['fallidas']} | {c['errores']} | {c['omitidas']} | {c['segundos']} |")
    t = {k: sum(c[k] for _, _, c in filas) for k in ("total", "aprobadas", "fallidas", "errores", "omitidas")}
    lineas.append(f"| **Total** | | **{t['total']}** | **{t['aprobadas']}** | **{t['fallidas']}** | **{t['errores']}** | **{t['omitidas']}** | |")
    estado = "APROBADO" if t["fallidas"] == 0 and t["errores"] == 0 and filas else "FALLIDO"
    return "## Resultado del pipeline: " + estado + "\n\n" + "\n".join(lineas) + "\n"


if __name__ == "__main__":
    print(markdown(resumen(sys.argv[1] if len(sys.argv) > 1 else "test/pipeline/reportes")))

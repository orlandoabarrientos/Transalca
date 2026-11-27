import datetime
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from resumen_junit import ETAPAS, contar, markdown, resumen

ETAPAS_PYTEST = [
    ("02_unitarias", "unit"),
    ("03_integracion", "integration"),
    ("04_backend", "backend"),
    ("05_humo", "smoke"),
    ("06_interfaz", "interfaz"),
]


def ejecutar(comando, log, entorno):
    inicio = time.time()
    with open(log, "w", encoding="utf-8") as salida:
        salida.write("$ " + " ".join(comando) + "\n\n")
        salida.flush()
        proceso = subprocess.run(comando, cwd=RAIZ, env=entorno, stdout=salida, stderr=subprocess.STDOUT, text=True)
    return proceso.returncode, round(time.time() - inicio, 1)


def main(destino):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    entorno = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", TRANSALCA_TURNSTILE="0")
    python = sys.executable
    registro = {"inicio": datetime.datetime.now().isoformat(timespec="seconds"), "equipo": platform.node(),
                "sistema": platform.platform(), "python": platform.python_version(), "etapas": []}
    codigo, segundos = ejecutar([python, "-m", "compileall", "-q", "app.py", "routes.py", "wsgi.py", "config", "controller", "model"],
                                destino / "01_instalacion.log", entorno)
    registro["etapas"].append({"etapa": "01 Instalación y compilación", "codigo_salida": codigo, "segundos": segundos})
    for nombre, marca in ETAPAS_PYTEST:
        xml = destino / f"{nombre}.xml"
        codigo, segundos = ejecutar([python, "-B", "-m", "pytest", "-m", marca, "-p", "no:cacheprovider",
                                     f"--junitxml={xml}", "-o", f"junit_suite_name={nombre[3:]}"],
                                    destino / f"{nombre}.log", entorno)
        conteo = contar(xml) if xml.exists() else {}
        registro["etapas"].append({"etapa": ETAPAS[nombre], "marca": marca, "codigo_salida": codigo, "segundos": segundos, **conteo})
        print(ETAPAS[nombre], conteo, f"{segundos}s", flush=True)
    registro["fin"] = datetime.datetime.now().isoformat(timespec="seconds")
    (destino / "resumen.json").write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
    (destino / "resumen.md").write_text(markdown(resumen(destino)), encoding="utf-8")
    return 0 if all(e["codigo_salida"] == 0 for e in registro["etapas"]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "test" / "pipeline" / "ejecucion_final"))

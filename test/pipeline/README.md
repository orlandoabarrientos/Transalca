# Pipeline de pruebas

El pipeline está en `.github/workflows/pruebas-transalca.yml` (GitHub Actions). Se ejecuta en cada push o
pull request a `main`, y también a mano desde la pestaña Actions (`workflow_dispatch`).

| Trabajo | Qué ejecuta | Reporte JUnit XML |
|---|---|---|
| 01 Instalación y compilación | `pip install` y `python -m compileall` | — |
| 02 Pruebas unitarias y funcionales | `pytest -m unit` | `02_unitarias.xml` |
| 03 Pruebas de integración | `pytest -m integration` con MariaDB 10.4 como servicio | `03_integracion.xml` |
| 04 Pruebas de backend / API y Postman | `pytest -m backend` (incluye newman) | `04_backend.xml` |
| 05 Pruebas de humo | `pytest -m smoke` (Playwright) | `05_humo.xml` |
| 06 Pruebas de interfaz | `pytest -m interfaz` (Selenium) | `06_interfaz.xml` |
| 07 Resumen | `resumen_junit.py` publica la tabla de resultados | — |

Cada etapa sube su XML como artefacto (`reporte-<etapa>`).

## Ejecución local

`ejecutar_pipeline.py` corre las mismas etapas y comandos en el equipo de desarrollo. Necesita MariaDB en
`127.0.0.1:3306` y, para la colección Postman, `newman` en el PATH:

```powershell
.\.venv\Scripts\python.exe test/pipeline/ejecutar_pipeline.py
```

Deja en `ejecucion_final/` un XML y un registro (`.log`) por etapa, `resumen.json` y `resumen.md`.
El captcha de inicio de sesión se desactiva durante las pruebas (`TRANSALCA_TURNSTILE=0`).

## Ejecución final (26/11/2026)

`ejecucion_final/` contiene la ejecución final: 3267 pruebas, 3267 aprobadas, 0 fallidas y 0 omitidas.

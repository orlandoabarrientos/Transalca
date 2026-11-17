# Pruebas automatizadas de Transalca

```
test/
├── conftest.py              # BD de prueba (fixtures de sesión), servidor HTTP real, stubs de servicios externos
├── helpers/                 # cargador de esquema, datos de prueba, clientes HTTP y archivos de muestra
├── unit/                    # unitarias con mocks (pytest-mock / unittest.mock), sin BD ni red
│   ├── conftest.py          # clientes Flask y sesiones compartidos
│   ├── <modulo>/            # controladores y modelos por módulo
│   ├── core/                # validación, guards, constructores SQL, cabeceras y errores de app.py
│   └── api_simulada/        # flujos HTTP completos sobre una BD simulada en memoria
├── integration/             # integración real contra db_transalca_test y db_mantenimiento_test
│   ├── negocio/             # venta→pago→stock, crédito, compras, comisiones, predicciones, facturas QR
│   ├── archivos/            # subida de imágenes, comprobantes y respaldos
│   └── <modulo>/            # auth, usuarios, roles, catálogo, vehículos, tickets, empresas, promociones, QR...
├── backend/                 # API por HTTP real (pytest + requests) contra un servidor sobre las BD _test
│   ├── autorizacion/        # matrices de permisos: cliente, empleado sin rol, vendedor, mecánico
│   ├── postman/             # colección y entorno Postman (se ejecutan con newman)
│   └── <modulo>/
├── smoke/                   # humo: servicios, BD, flujos vitales y pantallas en Chromium (Playwright)
└── sqlmap/ zap/ bandit/     # artefactos de escaneos de seguridad (no se ejecutan con pytest)
```

Las pruebas de `componente_ia/tests/` se mantienen en su ubicación original.

## Dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install pytest pytest-mock pytest-cov coverage requests playwright
.\.venv\Scripts\python.exe -m playwright install chromium
npm install -g newman
```

Las pruebas de integración, backend y humo necesitan MariaDB/MySQL (XAMPP). Las bases
`db_transalca_test` y `db_mantenimiento_test` se crean solas y reciben el esquema de `db/`.

## Ejecutar

```powershell
.\.venv\Scripts\python.exe -m pytest                     # todo (unos 4 minutos)
.\.venv\Scripts\python.exe -m pytest -m unit             # unitarias (segundos, sin MySQL)
.\.venv\Scripts\python.exe -m pytest -m integration      # integración
.\.venv\Scripts\python.exe -m pytest -m backend          # API por HTTP + colección Postman
.\.venv\Scripts\python.exe -m pytest -m smoke            # humo
.\.venv\Scripts\python.exe -m pytest --cov=app --cov=routes --cov=config --cov=controller --cov=model --cov-report=html
```

Variables opcionales: `TEST_DB_HOST`, `TEST_DB_PORT`, `TEST_DB_USER`, `TEST_DB_PASSWORD`,
`TEST_DB_TRANSALCA`, `TEST_DB_MANTENIMIENTO` (deben terminar en `_test`) y `TEST_DB_KEEP=1`.

Resultado de referencia: 3246 pasan y 1 se omite (la colección Postman, si `newman` no está instalado); 0 fallan y 0 `xfail`.

Ya no hay pruebas marcadas con `xfail`: los 40 bugs que estaban catalogados se corrigieron en el código
de la aplicación y sus pruebas ahora verifican el comportamiento correcto.

## Bugs corregidos

| ID | Corrección |
|---|---|
| BUG-AUTHZ-01..04 | Permisos por módulo aplicados a toda la API (`controller/_access.py`): clientes y empleados sin el permiso reciben 403; un mecánico ya no cambia su comisión |
| BUG-USR-01 | Usuarios: listado, detalle y búsqueda ya no devuelven `password_hash` |
| BUG-EXP-01 | `/componente_ia/` solo sirve los archivos del widget del asistente |
| BUG-QR-01 | Un cliente solo lee, borra o genera la imagen de sus propios QR |
| BUG-STK-01..03 | El carrito y el checkout verifican existencias; la orden se asigna a una sucursal con stock; aprobar un pago rechazado reabre la orden y descuenta |
| BUG-COM-01 | El porcentaje de comisión se valida (mayor a 0 y máximo 100) |
| BUG-AUTH-01, BUG-AUTH-02 | La recuperación de clave no revela si el correo existe; el parámetro `next` ya no permite `/\dominio` |
| BUG-UPL-01, BUG-UPL-02 | Las subidas verifican la firma real del archivo y exigen extensión **y** tipo MIME de imagen |
| BUG-NET-01 | Las tasas del BCV se consultan verificando TLS (la cadena incompleta del BCV se completa con su certificado emisor) |
| BUG-PROMO-01..03, BUG-SRV-01, BUG-CART-01 | `0` ya no se sustituye en silencio; asignar tarjeta a una promoción inexistente da 400; existe `DELETE /api/promotions/<id>` |
| BUG-VLOG-01, BUG-PRC-01..03, BUG-PM-01, BUG-INV-01, BUG-VAL-01..02 | Validación de kilometraje, precios, tasas, moneda, producto y sucursal del stock y valores `NaN` (400 en vez de 500) |
| BUG-API-01..03, BUG-HTTP-01 | JSON malformado, escalar o mayor a 16 MB responde 400/413; el contador del carrito es numérico; una sola cabecera `Server` |
| BUG-PRD-01..02, BUG-BIT-01..02, BUG-BAK-01 | Paginación acotada y validada; nombre de respaldo inválido da 400 |

Correcciones adicionales encontradas durante la revisión, con pruebas de regresión:

- Modelos compartidos entre hilos (prueba de carga de productos): cada hilo usa su propia instancia (`model/scoped.py`); `test/unit/core/test_modelos_por_hilo.py` lo verifica con 50 hilos.
- Ayuda / tickets: el personal puede abrir conversaciones con soporte y "Mis conversaciones" solo lista las propias.
- Servicio mecánico: eliminar un registro con comisión pendiente respondía 500.
- Fechas: la API enviaba las horas con sufijo `GMT` y se mostraban 4 horas antes.
- Páginas HTML revalidadas con 304 conservaban un `nonce` viejo y la CSP bloqueaba sus estilos.
- Roles: guardar permisos borraba todos los del rol antes de validar la lista nueva.
- Escáner: aprobar una validación de pago saltaba las reglas de stock de Pagos y no exigía el permiso de pagos.
- Eliminar o cambiar el estado de marcas, categorías, empresas, sucursales, usuarios, mecánicos o tickets inexistentes respondía "correctamente"; ahora 404. Un usuario ya no puede eliminarse ni desactivarse a sí mismo.
- Catálogo: los productos sin existencias se mostraban "Disponible"; ahora "Agotado" con el botón deshabilitado.
- Valores no textuales (listas, objetos, números) en formularios JSON provocaban 500 en unos 70 puntos; verificado con 65 805 peticiones anómalas sin ningún 5xx.

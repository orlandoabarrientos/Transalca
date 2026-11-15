# Módulos del sistema para pruebas de rendimiento

Documento de referencia de los módulos del sistema Transalca probados con los planes Apache JMeter ubicados en `test/jmeter/`.

- **Total de planes:** 153 archivos `.jmx`
- **Categorías:** 51 de carga, 51 de estrés y 51 de resistencia
- **Módulos cubiertos:** 51 (Suite completa: Admin, Portal Cliente, Autenticación, Procesos Batch y Servicios de Cómputo Pesado)
- **Credenciales usadas por los planes:** `admin@transalca.com` / `Admin123!`
- **Host/Puerto por defecto:** `localhost:5000` (variables `${HOST}` y `${PORT}` en cada plan)

---

## 1. Configuración de cada categoría

| Categoría | Usuarios | Ramp-up | Duración | Objetivo |
|---|---:|---:|---:|---|
| **Carga** | 50 | 30 s | 600 s (10 min) | Validar el comportamiento con el uso esperado |
| **Estrés** | 500 | 10 s | 300 s (5 min) | Encontrar el punto de quiebre del sistema |
| **Resistencia** | 30 | 60 s | 3600 s (60 min) | Verificar estabilidad y posibles fugas de memoria en periodos prolongados |

> En los planes que requieren permisos administrativos, se inicia sesión mediante `POST /auth/do_login`. En los flujos públicos (registro, recuperación, catálogo cliente, home), se ejecutan de manera directa emulando tráfico anónimo o de clientes finales.

---

## 2. Módulos cubiertos por las pruebas

| # | Módulo | Ruta en el sistema | Tipo | Endpoints ejercitados | Carga | Estrés | Resistencia |
|---:|---|---|---|---|:---:|:---:|:---:|
| 1 | Iniciar sesión | `/auth/login` | Autenticación | `POST /auth/do_login` | ✅ | ✅ | ✅ |
| 2 | Productos | `/admin/products` | Admin | `/api/products/`, `/update`, `/toggle` | ✅ | ✅ | ✅ |
| 3 | Categorías | `/admin/categories` | Admin | `/api/categories/`, `/update`, `/toggle` | ✅ | ✅ | ✅ |
| 4 | Marcas | `/admin/brands` | Admin | `/api/brands/`, `/update`, `/toggle` | ✅ | ✅ | ✅ |
| 5 | Proveedores | `/admin/suppliers` | Admin | `/api/suppliers/`, `/update`, `/toggle` | ✅ | ✅ | ✅ |
| 6 | Clientes | `/admin/clients` | Admin | `/api/clients/`, `/{cedula}`, `/{cedula}/toggle` | ✅ | ✅ | ✅ |
| 7 | Empresa | `/admin/companies` | Admin | `/api/companies/`, `/{rif}`, `/{rif}/toggle` | ✅ | ✅ | ✅ |
| 8 | Orden de Compra | `/admin/purchase_orders` | Admin | `/api/purchase-orders/`, `/{id}`, `/{id}/buy` | ✅ | ✅ | ✅ |
| 9 | Stock | `/admin/inventory` | Admin | `/api/inventory/`, `/low-stock`, `/sales-orders`, `/update-stock` | ✅ | ✅ | ✅ |
| 10 | Sucursales | `/admin/sucursales` | Admin | `/api/sucursales/`, `/{id}`, `/{id}/toggle` | ✅ | ✅ | ✅ |
| 11 | Servicios | `/admin/services` | Admin | `/api/services/`, `/{id}`, `/{id}/toggle` | ✅ | ✅ | ✅ |
| 12 | Servicio Mecánico | `/admin/service_mechanics` | Admin | `/api/service-mechanics/`, `/{id}`, `/{id}/status` | ✅ | ✅ | ✅ |
| 13 | Tickets Soporte | `/admin/tickets` | Admin | `/api/tickets/`, `/{id}`, `/{id}/status`, `/{id}/reply` | ✅ | ✅ | ✅ |
| 14 | Ayuda | `/client/help` | Portal cliente | `/api/tickets/`, `/{id}` | ✅ | ✅ | ✅ |
| 15 | Mecánicos | `/admin/mechanics` | Admin | `/api/mechanics/`, `/update`, `/delete` | ✅ | ✅ | ✅ |
| 16 | Crédito | `/admin/credit` | Admin | `/api/credit/`, `/stats`, `/{id}/status`, `/{id}/dates`, `/{id}/payment`, `/{id}/payments`, `/{id}/paid`, `/{id}/revert`, `/{id}/anular` | ✅ | ✅ | ✅ |
| 17 | Pagos | `/admin/payments` | Admin | `/api/payments/`, `/{id}`, `/{id}/approve`, `/{id}/reject` | ✅ | ✅ | ✅ |
| 18 | Métodos de Pago | `/admin/payment_methods` | Admin | `/api/payment-methods/`, `/{id}` | ✅ | ✅ | ✅ |
| 19 | Promociones | `/admin/promotions` | Admin | `/api/promotions/`, `/{id}` | ✅ | ✅ | ✅ |
| 20 | Fidelización | `/client/my_loyalty` | Portal cliente | `/api/promotions/`, `/{id}` | ✅ | ✅ | ✅ |
| 21 | Orden de Venta | `/admin/orders_sales` | Admin | `/api/inventory/sales-orders`, `/api/orders/{id}` | ✅ | ✅ | ✅ |
| 22 | Pedidos | `/client/my_orders` | Portal cliente | `/api/inventory/sales-orders`, `/api/orders/{id}` | ✅ | ✅ | ✅ |
| 23 | Carrito | `/client/cart` | Portal cliente | `/api/orders/cart`, `/add`, `/{id}/update`, `/{id}/remove` | ✅ | ✅ | ✅ |
| 24 | Usuarios | `/admin/users` | Admin | `/api/users/`, `/{id}` | ✅ | ✅ | ✅ |
| 25 | Roles | `/admin/roles` | Admin | `/api/roles/`, `/{id}` | ✅ | ✅ | ✅ |
| 26 | Códigos QR | `/admin/qr` | Admin | `/api/qr/`, `/{id}` | ✅ | ✅ | ✅ |
| 27 | Escáner QR | `/scanner` | Admin / Cliente | `/api/scanner/`, `/scan`, `/table-qrs`, `/{id}` | ✅ | ✅ | ✅ |
| 28 | Tasa de Cambio | `/admin/tasas` | Admin | `/api/tasas/`, `/{id}` | ✅ | ✅ | ✅ |
| 29 | Reportes | `/admin/reports` | Admin | `/api/reports/dashboard`, `/recent-orders`, `/query`, `/export` | ✅ | ✅ | ✅ |
| 30 | Respaldos | `/admin/backup` | Admin | `/api/backup/`, `/create`, `/delete/{id}` | ✅ | ✅ | ✅ |
| 31 | Mi Perfil | `/admin/profile` | Admin | `GET/PUT /api/profile/` | ✅ | ✅ | ✅ |
| 32 | Vehículos | — (API oculta en sidebar) | Admin | `/api/vehicles/`, `?cliente`, `/{placa}`, `/{placa}/cauchos`, `/{placa}/km` | ✅ | ✅ | ✅ |
| 33 | Bitácora Vehículo | `/admin/vehicle_log` | Admin | `/api/vehicle-log/admin`, `/predictions`, `/predictions/client/{cedula}`, `/vehicle/{placa}`, `/client/{cedula}`, `/{id}`, `/oil-changes/{placa}`, `/predictions/{id}/attend` | ✅ | ✅ | ✅ |
| 34 | Bitácora | `/admin/bitacora` | Admin | `/api/bitacora/`, `/user/{id}`, `/module/{modulo}`, `/search`, `/filter` | ✅ | ✅ | ✅ |
| 35 | Módulos | `/admin/modulos` | Admin | `/api/modulos/`, `/sidebar`, `/permissions-list`, `/check-unique`, `/{id}` | ✅ | ✅ | ✅ |
| 36 | Dashboard | `/admin/dashboard` | Admin | `/api/reports/dashboard`, `/api/stats/revenue`, `/status`, `/products`, `/payments`, `/services` | ✅ | ✅ | ✅ |
| 37 | Reportes Estadísticos | `/admin/report_stats` | Admin | `/api/stats/*`, `/api/reports/dashboard`, `/api/reports/recent-orders` | ✅ | ✅ | ✅ |
| 38 | Comisiones | — (API oculta en sidebar) | Admin | `/api/commissions/`, `?mecanico`, `/{id}`, `/summary/{cedula}`, `/{sm_id}/percentage`, `/auto/{sm_id}` | ✅ | ✅ | ✅ |
| 39 | Notificaciones | — (API oculta en sidebar) | Admin | `/api/notifications/`, `/unread`, `/count`, `/{id}/read`, `/read-all`, `/{id}` | ✅ | ✅ | ✅ |
| 40 | Tasas BCV/Binance | — (consumida por el frontend) | Backend | `/api/rates/`, `/bcv`, `/binance`, `/api/pricing/rates`, `/rates/active`, `/calculate` | ✅ | ✅ | ✅ |
| 41 | Precios | — (API) | Admin | `/api/pricing/rates`, `/rates/active`, `/settings`, `/calculate`, `/rates/manual` | ✅ | ✅ | ✅ |
| 42 | Asistente IA | Chat flotante / `/api/asistente` | Backend IA | `/api/asistente/health`, `/api/asistente/mensaje` | ✅ | ✅ | ✅ |
| 43 | Guía | `/admin/guide` | Admin (página estática) | `/admin/guide`, `/api/modulos/sidebar` | ✅ | ✅ | ✅ |
| 44 | Registro de Clientes | `/auth/register` | Autenticación | `GET /auth/register`, `POST /auth/check-unique`, `POST /auth/do_register` | ✅ | ✅ | ✅ |
| 45 | Recuperación Contraseña | `/auth/recover` | Autenticación | `GET /auth/recover`, `POST /auth/do_recover`, `GET /auth/reset`, `POST /auth/do_reset` | ✅ | ✅ | ✅ |
| 46 | Catálogo Cliente | `/client/catalog` | Portal cliente | `GET /client/catalog`, `/api/products/`, `/api/categories/`, `/api/brands/`, `/api/services/`, `/api/pricing/rates` | ✅ | ✅ | ✅ |
| 47 | Home y Portal Público | `/client/home` | Portal cliente | `GET /client/home`, `/api/promotions/`, `/api/sucursales/`, `/api/pricing/rates/active` | ✅ | ✅ | ✅ |
| 48 | Vehículos Búsqueda | `/api/vehicles/` | Admin | `GET /api/vehicles/`, `GET /api/vehicles/?q={q}`, `GET /api/vehicles/{placa}`, `/cauchos`, `/km` | ✅ | ✅ | ✅ |
| 49 | Bitácora del Cliente | `/client/vehicle_log` | Portal cliente | `GET /client/vehicle_log`, `/api/vehicle-log/vehicle/{placa}`, `/oil-changes/{placa}`, `/predictions/client/{cedula}` | ✅ | ✅ | ✅ |
| 50 | Ciclo Predicciones Batch | `/api/vehicle-log` | Backend Batch | `GET /api/vehicle-log/predictions`, `POST /api/vehicle-log/run-cycle` | ✅ | ✅ | ✅ |
| 51 | OCR Títulos Vehiculares | `/api/vehicles/scan-title` | Cómputo OCR | `POST /api/vehicles/scan-title` (Multipart file upload) | ✅ | ✅ | ✅ |

---

## 3. Criterios de Ingeniería de Rendimiento Aplicados

### 3.1 Carga
- Configuración: **50 usuarios**, ramp-up **30 s**, duración **600 s**.
- Se ejecuta el flujo funcional completo del módulo.
- Endpoints de creación utilizan variables aleatorias identificables (`TST...`, `client_${random_id}@transalca.test`).

### 3.2 Estrés
- Configuración: **500 usuarios**, ramp-up **10 s**, duración **300 s**.
- Se priorizan lecturas y verificaciones de alta frecuencia (como `/auth/check-unique` y consultas de catálogo) para encontrar el punto de saturación de sockets, CPU y conexiones a MySQL sin corromper la base de datos.
- En OCR (`ocr_vehiculo`), permite observar la sobrecarga del motor Tesseract y la memoria RAM del servidor Flask.

### 3.3 Resistencia
- Configuración: **30 usuarios**, ramp-up **60 s**, duración **3600 s** (1 hora continua).
- Orientado a detectar:
  - Fugas de memoria (Memory Leaks) en Python/Flask y garbage collection.
  - Agotamiento de pools de conexiones en PyMySQL.
  - Bloqueos de tablas o filas en MySQL durante ejecuciones batch (`run-cycle`).

### 3.4 Consideraciones Especiales y Correcciones Técnicas

| Caso | Diagnóstico y Decisión de Ingeniería |
|---|---|
| **Búsqueda de Vehículos (`/api/vehicles/?q=`)** | Se corrigió el bug funcional en `model/vehicle_model.py` (`VehicleModel._search`), donde la consulta SQL requería 5 parámetros (`LIKE` en placa, marca, modelo, nombre cliente, apellido cliente) pero solo se suministraban 4 tuplas. Una vez corregido, se incluyó el plan de rendimiento `vehiculos_busqueda`. |
| **OCR de Títulos Vehiculares (`/api/vehicles/scan-title`)** | Operación intensiva en CPU. El plan usa subida multipart del archivo de prueba `test/jmeter/assets/sample_document.png` para evaluar la degradación del servidor bajo concurrencia. |
| **Throttling en Autenticación (`/auth/do_recover`)** | Protegido con `RecoveryThrottle`. En pruebas de estrés masivas devolverá código HTTP 429 como comportamiento esperado de seguridad. |
| **Ciclo Batch (`/api/vehicle-log/run-cycle`)** | Plan independiente `predicciones_batch` para aislar el impacto del batch processing del resto del tráfico operativo. |
| **Filtros y Mantenimiento** | No poseen rutas REST independientes; sus lógicas se evalúan dentro de `reportes`, `bitacora` y `respaldos`. |

---

## 4. Cómo ejecutar una prueba

JMeter debe estar instalado y disponible en el `PATH` (o usar `bin/jmeter.bat`).

### Carga
```powershell
jmeter -n -t test/jmeter/carga/carga_catalogo_cliente.jmx -l resultados/carga_catalogo.jtl -e -o reportes/carga_catalogo
```

### Estrés
```powershell
jmeter -n -t test/jmeter/estres/estres_registro_cliente.jmx -l resultados/estres_registro.jtl -e -o reportes/estres_registro
```

### Resistencia
```powershell
jmeter -n -t test/jmeter/resistencia/resistencia_home_cliente.jmx -l resultados/resistencia_home.jtl -e -o reportes/resistencia_home
```

> La carpeta indicada en `-o` **no debe existir** antes de ejecutar el comando.

---

## 5. Convención de nombres

```
test/jmeter/
├── assets/          sample_document.png (imágenes para pruebas OCR)
├── carga/          carga_<modulo>.jmx
├── estres/         estres_<modulo>.jmx
└── resistencia/    resistencia_<modulo>.jmx
```

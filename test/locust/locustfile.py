
import os
import random
import uuid
from locust import HttpUser, task, between


class ProductoCRUDUser(HttpUser):

    host = os.getenv("LOCUST_HOST", "http://127.0.0.1:5000")

    wait_time = between(1, 3)

    def on_start(self):
        self.codigos_creados = []

        self.categoria_default = "Filtros"
        self.marca_default = "Generica"
        self.sucursal_id_default = 1

        credenciales = {
            "email": os.getenv("LOCUST_USER_EMAIL", "admin@transalca.com"),
            "password": os.getenv("LOCUST_USER_PASSWORD", "Admin123!"),
        }

        with self.client.post(
            "/auth/do_login",
            json=credenciales,
            name="00_Auth - [POST] Iniciar Sesión (on_start)",
            catch_response=True,
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Error al iniciar sesión: HTTP {response.status_code}")

        self._cargar_datos_referencia()

    def _cargar_datos_referencia(self):
        resp_cat = self.client.get("/api/categories/active", name="00_Init - [GET] Categorías Activas")
        if resp_cat.status_code == 200:
            cats = resp_cat.json().get("data") or []
            if cats:
                self.categoria_default = cats[0].get("nombre_categoria") or cats[0].get("nombre") or self.categoria_default

        resp_brand = self.client.get("/api/brands/active", name="00_Init - [GET] Marcas Activas")
        if resp_brand.status_code == 200:
            brands = resp_brand.json().get("data") or []
            if brands:
                self.marca_default = brands[0].get("nombre_marca") or brands[0].get("nombre") or self.marca_default

        resp_suc = self.client.get("/api/sucursales/active", name="00_Init - [GET] Sucursales Activas")
        if resp_suc.status_code == 200:
            sucs = resp_suc.json().get("data") or []
            if sucs:
                self.sucursal_id_default = int(sucs[0].get("id_sucursal") or sucs[0].get("id") or 1)


    @task(4)
    def leer_productos_activos_catalogo(self):
        with self.client.get(
            "/api/products/active?page=1&per_page=10",
            name="01_CRUD_READ - [GET] Consultar Activos (/api/products/active)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                response.success()
            else:
                response.failure(f"Fallo en GET activos: HTTP {response.status_code}")

    @task(3)
    def leer_listado_general_productos(self):
        with self.client.get(
            "/api/products/?page=1&per_page=10",
            name="02_CRUD_READ - [GET] Listar Productos Paginados (/api/products/)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                datos = response.json().get("data") or []
                if datos and not self.codigos_creados:
                    codigo_existente = datos[0].get("codigo")
                    if codigo_existente:
                        self.codigos_creados.append(codigo_existente)
                response.success()
            else:
                response.failure(f"Fallo en GET listado: HTTP {response.status_code}")

    @task(2)
    def leer_detalle_y_busqueda_producto(self):
        with self.client.get(
            "/api/products/search?q=filtro",
            name="03_CRUD_READ - [GET] Buscar Productos (/api/products/search)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                response.success()
            else:
                response.failure(f"Fallo en GET búsqueda: HTTP {response.status_code}")

        if self.codigos_creados:
            codigo = random.choice(self.codigos_creados)
            with self.client.get(
                f"/api/products/detail/{codigo}",
                name="04_CRUD_READ - [GET] Detalle por Código (/api/products/detail/[codigo])",
                catch_response=True,
            ) as response:
                if response.status_code in (200, 404):
                    response.success()
                else:
                    response.failure(f"Fallo en GET detalle: HTTP {response.status_code}")


    @task(2)
    def crear_producto_post(self):
        sufijo_unico = uuid.uuid4().hex[:6].upper()
        codigo_nuevo = f"LOC-{sufijo_unico}"

        nuevo_producto = {
            "codigo": codigo_nuevo,
            "nombre": "Repuesto Prueba Carga Locust",
            "descripcion": f"Producto generado automaticamente por Locust ({codigo_nuevo})",
            "precio": str(round(random.uniform(10.0, 250.0), 2)),
            "categoria": self.categoria_default,
            "marca": self.marca_default,
            "sucursal_ids": [self.sucursal_id_default],
        }

        with self.client.post(
            "/api/products/",
            json=nuevo_producto,
            name="05_CRUD_CREATE - [POST] Crear Producto (/api/products/)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                self.codigos_creados.append(codigo_nuevo)
                response.success()
            else:
                response.failure(f"Fallo en POST crear producto: HTTP {response.status_code} - {response.text[:120]}")


    @task(2)
    def actualizar_producto_put(self):
        if not self.codigos_creados:
            self.crear_producto_post()
            return

        codigo_objetivo = random.choice(self.codigos_creados)
        datos_actualizados = {
            "old_codigo": codigo_objetivo,
            "codigo": codigo_objetivo,
            "nombre": "Repuesto Actualizado por Locust",
            "descripcion": f"Descripcion modificada mediante metodo PUT para {codigo_objetivo}",
            "precio": str(round(random.uniform(15.0, 300.0), 2)),
            "categoria": self.categoria_default,
            "marca": self.marca_default,
            "sucursal_ids": [self.sucursal_id_default],
        }

        with self.client.put(
            "/api/products/update",
            json=datos_actualizados,
            name="06_CRUD_UPDATE - [PUT] Actualizar Producto (/api/products/update)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                response.success()
            else:
                response.failure(f"Fallo en PUT actualizar producto: HTTP {response.status_code} - {response.text[:120]}")


    @task(1)
    def eliminar_producto_crud(self):
        if not self.codigos_creados:
            return

        codigo_eliminar = self.codigos_creados.pop()

        with self.client.put(
            "/api/products/toggle",
            json={"codigo": codigo_eliminar},
            name="07_CRUD_DELETE - [PUT] Eliminar/Desactivar Producto (/api/products/toggle)",
            catch_response=True,
        ) as response:
            if response.status_code in (200, 404):
                response.success()
            else:
                response.failure(f"Fallo al desactivar producto: HTTP {response.status_code}")

        with self.client.delete(
            f"/api/products/{codigo_eliminar}",
            name="08_CRUD_DELETE - [DELETE] Petición HTTP DELETE (/api/products/[codigo])",
            catch_response=True,
        ) as response:
            if response.status_code in (200, 204, 404, 405):
                response.success()
            else:
                response.failure(f"Error inesperado en petición DELETE: HTTP {response.status_code}")

    @task(2)
    def actualizar_producto_put(self):
        if not self.codigos_creados:
            self.crear_producto_post()
            return

        codigo_objetivo = random.choice(self.codigos_creados)
        datos_actualizados = {
            "old_codigo": codigo_objetivo,
            "codigo": codigo_objetivo,
            "nombre": "Repuesto Actualizado por Locust",
            "descripcion": f"Descripcion modificada mediante metodo PUT para {codigo_objetivo}",
            "precio": str(round(random.uniform(15.0, 300.0), 2)),
            "categoria": self.categoria_default,
            "marca": self.marca_default,
            "sucursal_ids": [self.sucursal_id_default],
        }

        with self.client.put(
            "/api/products/update",
            json=datos_actualizados,
            name="06_CRUD_UPDATE - [PUT] Actualizar Producto (/api/products/update)",
            catch_response=True,
        ) as response:
            if response.status_code == 200 and response.json().get("status") == "success":
                response.success()
            else:
                response.failure(f"Fallo en PUT actualizar producto: HTTP {response.status_code} - {response.text[:120]}")


    @task(1)
    def eliminar_producto_crud(self):
        if not self.codigos_creados:
            return

        codigo_eliminar = self.codigos_creados.pop()

        with self.client.put(
            "/api/products/toggle",
            json={"codigo": codigo_eliminar},
            name="07_CRUD_DELETE - [PUT] Eliminar/Desactivar Producto (/api/products/toggle)",
            catch_response=True,
        ) as response:
            if response.status_code in (200, 404):
                response.success()
            else:
                response.failure(f"Fallo al desactivar producto: HTTP {response.status_code}")

        with self.client.delete(
            f"/api/products/{codigo_eliminar}",
            name="08_CRUD_DELETE - [DELETE] Petición HTTP DELETE (/api/products/[codigo])",
            catch_response=True,
        ) as response:
            if response.status_code in (200, 204, 404, 405):
                response.success()
            else:
                response.failure(f"Error inesperado en petición DELETE: HTTP {response.status_code}")


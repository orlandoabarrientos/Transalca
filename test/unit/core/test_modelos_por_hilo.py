import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from controller import product_controller, ticket_controller
from model.product_model import ProductModel
from model.scoped import ThreadScopedModel, scoped
from model.ticket_model import TicketModel

HILOS = 50
LATENCIA = 0.01


class _Contador:
    def __init__(self):
        self.valor = None


class TestProxyPorHilo:

    def test_el_mismo_hilo_reutiliza_la_instancia(self):
        modelo = scoped(_Contador)
        assert isinstance(modelo, ThreadScopedModel)
        modelo.valor = 7
        assert modelo.valor == 7
        assert modelo._instance() is modelo._instance()

    def test_cada_hilo_recibe_su_propia_instancia(self):
        modelo = scoped(_Contador)
        modelo.valor = "principal"
        vistos = {}

        def trabajar(nombre):
            vistos[nombre + "_antes"] = modelo.valor
            modelo.valor = nombre
            time.sleep(LATENCIA)
            vistos[nombre] = modelo.valor

        hilos = [threading.Thread(target=trabajar, args=(f"h{i}",)) for i in range(8)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()
        assert modelo.valor == "principal"
        for i in range(8):
            assert vistos[f"h{i}_antes"] is None
            assert vistos[f"h{i}"] == f"h{i}"

    def test_asignar_y_borrar_atributos_afecta_solo_a_la_instancia_del_hilo(self):
        modelo = scoped(_Contador)
        modelo.extra = 1
        assert modelo.extra == 1
        del modelo.extra
        assert not hasattr(modelo, "extra")

    def test_los_controladores_usan_modelos_por_hilo(self):
        import controller
        import pkgutil
        import importlib
        compartidos = []
        for info in pkgutil.iter_modules(controller.__path__):
            if not info.name.endswith("_controller"):
                continue
            modulo = importlib.import_module(f"controller.{info.name}")
            for nombre, valor in vars(modulo).items():
                if nombre.endswith("model") and not isinstance(valor, (ThreadScopedModel, type)) and hasattr(valor, "ejecutar"):
                    if type(valor).__name__ != "BackupModel":
                        compartidos.append(f"{info.name}.{nombre}")
        assert compartidos == []


class TestCarreraEnProductos:

    @pytest.fixture
    def bd_lenta(self, monkeypatch):
        registros = {"insert": [], "stock": []}
        candado = threading.Lock()

        def fetch_one(self, db, sql, params=None):
            time.sleep(LATENCIA)
            if "FROM categorias" in sql or "FROM marcas" in sql:
                return {"ok": 1}
            return None

        def fetch_all(self, db, sql, params=None):
            time.sleep(LATENCIA)
            if "SHOW COLUMNS" in sql:
                return [{"Field": c} for c in ("codigo", "nombre_producto", "descripcion_producto", "precio_producto", "categoria", "marca", "imagen_producto")]
            return []

        def insert(self, db, sql, params=None):
            time.sleep(LATENCIA)
            with candado:
                if "INTO productos" in sql or "INTO `productos`" in sql:
                    registros["insert"].append((threading.get_ident(), params[0], params[1]))
                elif "INTO stock" in sql:
                    registros["stock"].append((threading.get_ident(), params[0]))
            return 1

        def update(self, db, sql, params=None):
            time.sleep(LATENCIA)
            return 1

        for nombre, funcion in (("fetch_one", fetch_one), ("fetch_all", fetch_all), ("insert", insert), ("update", update)):
            monkeypatch.setattr(ProductModel, nombre, funcion)
        return registros

    def test_cada_peticion_inserta_su_propio_producto(self, bd_lenta):
        esperado = {}
        candado = threading.Lock()

        def crear(i):
            codigo = f"PROD-{i:03d}"
            with candado:
                esperado[threading.get_ident()] = codigo
            product_controller.model.ejecutar("create", {
                "codigo": codigo, "nombre": f"Producto numero {i}", "precio": "10.00",
                "categoria": "Cauchos", "marca": "Marca", "sucursal_ids": [1],
            })

        with ThreadPoolExecutor(max_workers=HILOS) as pool:
            list(pool.map(crear, range(HILOS)))

        assert len(bd_lenta["insert"]) == HILOS
        assert {codigo for _, codigo, _ in bd_lenta["insert"]} == {f"PROD-{i:03d}" for i in range(HILOS)}
        for hilo, codigo, nombre in bd_lenta["insert"]:
            assert codigo == esperado[hilo]
            assert nombre == f"Producto numero {int(codigo.split('-')[1])}"
        assert sorted(codigo for _, codigo in bd_lenta["stock"]) == sorted(f"PROD-{i:03d}" for i in range(HILOS))
        for hilo, codigo in bd_lenta["stock"]:
            assert codigo == esperado[hilo]

    def test_una_instancia_compartida_si_mezcla_los_datos(self, bd_lenta):
        compartido = ProductModel()

        def crear(i):
            compartido.ejecutar("create", {
                "codigo": f"PROD-{i:03d}", "nombre": f"Producto numero {i}", "precio": "10.00",
                "categoria": "Cauchos", "marca": "Marca", "sucursal_ids": [1],
            })

        with ThreadPoolExecutor(max_workers=HILOS) as pool:
            list(pool.map(crear, range(HILOS)))

        codigos = [codigo for _, codigo, _ in bd_lenta["insert"]]
        assert len(set(codigos)) < HILOS


class TestCarreraEnTickets:

    def test_cada_ticket_queda_a_nombre_de_su_cliente(self, monkeypatch):
        insertados = []
        candado = threading.Lock()

        def insert(self, db, sql, params=None):
            time.sleep(LATENCIA)
            with candado:
                insertados.append((params[0], params[3]))
            return 1

        def ensure_client(self, cedula):
            time.sleep(LATENCIA)

        monkeypatch.setattr(TicketModel, "insert", insert)
        monkeypatch.setattr(TicketModel, "_ensure_client", ensure_client)

        def crear(i):
            ticket_controller.model.ejecutar("create", {
                "cliente_cedula": f"V-{10000000 + i}", "asunto": f"Asunto {i}", "descripcion": "x", "prioridad": "media",
            })

        with ThreadPoolExecutor(max_workers=HILOS) as pool:
            list(pool.map(crear, range(HILOS)))

        assert len(insertados) == HILOS
        for cedula, asunto in insertados:
            assert asunto == f"Asunto {int(cedula.split('-')[1]) - 10000000}"

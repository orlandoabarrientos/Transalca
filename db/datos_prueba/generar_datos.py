import argparse
import json
import random
import sys
import time
import unicodedata
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pymysql

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "test"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalogo_excel import leer_catalogo
from werkzeug.security import generate_password_hash

INICIO = datetime(2026, 6, 1, 8, 0)
FIN = datetime(2026, 12, 2, 18, 0)
CENT = Decimal("0.01")
TOTAL_CLIENTES = 91
TOTAL_EMPRESAS = 12

SUCURSALES = [
    (1, "Transalca Principal", "Calle 42, Barquisimeto, Lara", "04120583816", "principal@transalcagroup.com"),
    (2, "RT Tires Cabudare", "Av. La Mata con calle 1, Edif. Kairos, Cabudare, Lara", "04245553904", "cabudare@transalcagroup.com"),
]
SQL_SUCURSALES = Path(__file__).resolve().parent / "sucursales.sql"

PROVEEDORES = [
    ("J", "J-40587213-6", "Importadora Cauchos del Centro C.A.", "04125561230", "ventas@cauchosdelcentro.com.ve", "Zona Industrial II, Barquisimeto, Lara", ("Cauchos",)),
    ("J", "J-31452890-1", "Distribuidora Lara Neumaticos C.A.", "04245518877", "pedidos@laraneumaticos.com", "Av. Florencio Jimenez km 3, Barquisimeto, Lara", ("Cauchos",)),
    ("J", "J-50122987-4", "Lubricantes Occidente 2020 C.A.", "04165033412", "administracion@lubrioccidente.com", "Calle 30 entre carreras 18 y 19, Barquisimeto, Lara", ("Lubricantes",)),
    ("J", "J-41998763-0", "Comercializadora Aceites y Grasas El Tocuyo C.A.", "04245209981", "aceitesgrasas.tocuyo@gmail.com", "Av. Fraternidad, El Tocuyo, Lara", ("Lubricantes",)),
    ("J", "J-30765432-8", "Baterias y Electricos Barquisimeto C.A.", "04145552398", "compras@bateriasbqto.com", "Carrera 21 con calle 40, Barquisimeto, Lara", ("Baterias",)),
    ("J", "J-29871234-5", "Suministros Automotrices Venlara C.A.", "04125098834", "venlara.suministros@hotmail.com", "Av. Libertador, Centro Empresarial Del Este, Barquisimeto, Lara", ("Lubricantes", "Baterias")),
]

MECANICOS = [
    ("V", "V-15432876", "Jose Gregorio", "Mendoza", "04145023311", "Alineacion y balanceo"),
    ("V", "V-18765432", "Luis Alberto", "Rodriguez", "04245117765", "Cauchos y montura"),
    ("V", "V-20456789", "Carlos Eduardo", "Pineda", "04125540012", "Cambio de aceite y lubricacion"),
    ("V", "V-12987654", "Ramon", "Escalona", "04265590044", "Mecanica general y frenos"),
    ("E", "E-84321567", "Wilmer", "Ojeda", "04165098873", "Electricidad automotriz y baterias"),
]

METODOS_PAGO = [
    ("Pago Movil", 0, "bs", "Banesco 0414-5501234 J-50188321-4"),
    ("Transferencia Bancaria", 0, "bs", "Banco de Venezuela 0102-0450-12-0001234567"),
    ("Punto de Venta", 0, "bs", ""),
    ("Efectivo en Divisas", 0, "usd", ""),
    ("Zelle", 0, "usd", "pagos@transalcagroup.com"),
    ("Binance Pay", 0, "usd", "Binance ID 381559012"),
    ("Credito Empresarial", 1, "usd", "Solo empresas con linea aprobada"),
]

NOMBRES_H = ["Jose", "Luis", "Carlos", "Juan", "Pedro", "Miguel", "Rafael", "Jesus", "Manuel", "Francisco", "Antonio", "Alejandro", "Daniel", "David", "Gabriel", "Oscar", "Ricardo", "Eduardo", "Andres", "Victor", "Hector", "Richard", "Yonathan", "Wilmer", "Freddy", "Edgar", "Nelson", "Douglas", "Leonardo", "Kevin", "Jorge", "Ramon", "Ender", "Gustavo", "Elvis", "Jhonny", "Alexis", "Simon", "Rodolfo", "Henry"]
NOMBRES_M = ["Maria", "Ana", "Carmen", "Luisa", "Rosa", "Yolanda", "Gabriela", "Andreina", "Daniela", "Mariana", "Patricia", "Carolina", "Yelitza", "Karina", "Lorena", "Johana", "Fabiola", "Milagros", "Sofia", "Valentina", "Isabel", "Elena", "Beatriz", "Nathaly", "Yusmary", "Desiree", "Oriana", "Marbelis", "Maryori", "Genesis"]
SEGUNDOS_H = ["Gregorio", "Alberto", "Antonio", "Rafael", "Enrique", "Jose", "Manuel", "David", "Alejandro", "Ramon", ""]
SEGUNDOS_M = ["Jose", "Alejandra", "Elena", "Gabriela", "Victoria", "Andreina", "del Carmen", "Isabel", "Fernanda", ""]
APELLIDOS = ["Perez", "Rodriguez", "Gonzalez", "Hernandez", "Garcia", "Martinez", "Lopez", "Sanchez", "Ramirez", "Torres", "Mendoza", "Escalona", "Colmenarez", "Pineda", "Suarez", "Gimenez", "Alvarado", "Rivero", "Mujica", "Yepez", "Freitez", "Pacheco", "Querales", "Oropeza", "Vargas", "Castillo", "Silva", "Rojas", "Medina", "Montero", "Barrios", "Carrasco", "Linarez", "Sequera", "Arrieche", "Crespo", "Moreno", "Duran", "Chirinos", "Pernalete", "Tovar", "Leal", "Bracho", "Urdaneta", "Marquez", "Peraza", "Bastidas", "Camacaro", "Riera", "Navas"]
ZONAS = ["Urb. Del Este", "Urb. El Parral", "Barrio Union", "Urb. Patarata", "Urb. La Rosaleda", "Sector Pueblo Nuevo", "Urb. Santa Elena", "Urb. Nueva Segovia", "Urb. Los Cardones", "Urb. La Mora, Cabudare", "Urb. Valle Hondo, Cabudare", "Urb. El Trigal, Cabudare", "Sector Tamaca", "Urb. Fundalara", "Urb. Bararida", "Urb. Las Trinitarias", "Sector Bobare", "Urb. El Ujano", "Urb. Los Libertadores", "Quibor, Jimenez", "Carora, Torres", "Duaca, Crespo"]
DOMINIOS = ["gmail.com"] * 9 + ["hotmail.com"] * 4 + ["yahoo.com"] * 2 + ["outlook.com"] * 2 + ["yahoo.es", "icloud.com", "live.com", "cantv.net"]
APODOS = ["eltigre", "rayo", "cauchero", "elgocho", "chamo", "negrito", "flaco", "elcatire", "pana", "turbo", "elmono", "gocho", "maracucho", "llanero", "guaro", "piloto", "motorista", "pistolero", "elgordo", "chino"]

EMPRESAS = [
    ("J-40123987-2", "Transporte Turbio Express C.A.", "Transporte de carga", 2500, 30),
    ("J-31876543-0", "Agropecuaria El Cuji C.A.", "Agropecuario", 1800, 30),
    ("J-29654321-7", "Distribuidora de Alimentos Lara 2000 C.A.", "Distribucion de alimentos", 3000, 30),
    ("J-50234876-1", "Constructora Obelisco Occidente C.A.", "Construccion", 2200, 15),
    ("J-41567890-3", "Taxi Ejecutivo Crepuscular C.A.", "Transporte de pasajeros", 900, 15),
    ("J-30987123-9", "Farmacias Santa Rosalia C.A.", "Farmaceutico", 700, 15),
    ("J-49876012-4", "Mudanzas y Fletes Los Andes C.A.", "Transporte de carga", 1500, 30),
    ("J-31234098-6", "Inversiones Cardenalito 77 C.A.", "Comercio al mayor", 1200, 15),
    ("G-20009876-5", "Alcaldia del Municipio Palavecino", "Sector publico", 4000, 30),
    ("J-40765123-8", "Cooperativa Transporte Rapido Cabudare R.L.", "Transporte de pasajeros", 1600, 15),
    ("J-50678234-0", "Servicios Petroleros Lara Oil C.A.", "Servicios petroleros", 3500, 30),
    ("J-29543210-2", "Embotelladora Aguas Terepaima C.A.", "Manufactura", 2000, 30),
]
CARGOS = ["Representante legal", "Encargado de flota", "Persona autorizada", "Otro"]

VEHICULOS_LIVIANOS = [
    ("Toyota", "Corolla", "Sedan", (2008, 2022), "185/65R15", "15W40"),
    ("Toyota", "Yaris", "Sedan", (2006, 2019), "175/65R14", "15W40"),
    ("Toyota", "Hilux", "Pickup", (2006, 2023), "265/70R16", "15W40"),
    ("Toyota", "Fortuner", "Camioneta", (2009, 2022), "265/65R17", "15W40"),
    ("Toyota", "4Runner", "Camioneta", (2004, 2020), "265/70R17", "20W50"),
    ("Toyota", "Land Cruiser Machito", "Camioneta", (1998, 2014), "235/85R16", "20W50"),
    ("Chevrolet", "Aveo", "Sedan", (2006, 2015), "185/60R14", "20W50"),
    ("Chevrolet", "Spark", "Hatchback", (2007, 2015), "155/80R13", "20W50"),
    ("Chevrolet", "Optra", "Sedan", (2005, 2012), "195/55R15", "20W50"),
    ("Chevrolet", "Silverado", "Pickup", (2005, 2021), "265/70R17", "15W40"),
    ("Chevrolet", "Cruze", "Sedan", (2011, 2016), "205/60R16", "5W30"),
    ("Chevrolet", "Captiva", "Camioneta", (2008, 2016), "235/60R17", "5W30"),
    ("Ford", "Fiesta", "Hatchback", (2004, 2017), "185/60R15", "20W50"),
    ("Ford", "Explorer", "Camioneta", (2006, 2020), "245/65R17", "5W30"),
    ("Ford", "F-150", "Pickup", (2005, 2021), "265/70R17", "5W30"),
    ("Ford", "EcoSport", "Camioneta", (2005, 2018), "205/60R16", "15W40"),
    ("Fiat", "Palio", "Hatchback", (2002, 2014), "175/70R13", "20W50"),
    ("Fiat", "Siena", "Sedan", (2004, 2014), "175/70R14", "20W50"),
    ("Mitsubishi", "Lancer", "Sedan", (2004, 2015), "195/60R15", "15W40"),
    ("Mitsubishi", "Montero Sport", "Camioneta", (2004, 2017), "265/70R16", "15W40"),
    ("Mitsubishi", "L200", "Pickup", (2008, 2020), "245/70R16", "15W40"),
    ("Hyundai", "Getz", "Hatchback", (2004, 2011), "175/65R14", "20W50"),
    ("Hyundai", "Accent", "Sedan", (2006, 2019), "185/65R14", "15W40"),
    ("Hyundai", "Tucson", "Camioneta", (2007, 2021), "225/60R17", "5W30"),
    ("Kia", "Rio", "Sedan", (2006, 2020), "185/65R15", "15W40"),
    ("Kia", "Sportage", "Camioneta", (2008, 2021), "225/60R17", "5W30"),
    ("Renault", "Logan", "Sedan", (2007, 2016), "185/65R15", "15W40"),
    ("Renault", "Sandero", "Hatchback", (2009, 2017), "185/65R15", "15W40"),
    ("Chery", "Arauca", "Sedan", (2011, 2016), "185/65R14", "15W40"),
    ("Chery", "Tiggo", "Camioneta", (2010, 2020), "215/65R16", "15W40"),
    ("Jeep", "Grand Cherokee", "Camioneta", (2005, 2019), "245/65R17", "5W30"),
    ("Nissan", "Frontier", "Pickup", (2008, 2020), "255/70R16", "15W40"),
    ("Volkswagen", "Gol", "Hatchback", (2004, 2015), "175/70R14", "20W50"),
]
VEHICULOS_CARGA = [
    ("Ford", "Cargo 815", "Camion", (2008, 2018), "215/75R17.5", "15W40"),
    ("Chevrolet", "NPR", "Camion", (2007, 2019), "7.50R16", "15W40"),
    ("Iveco", "Daily 70C16", "Camion", (2010, 2020), "7.50R16", "15W40"),
    ("Mack", "Granite", "Gandola", (2006, 2016), "11R22.5", "15W40"),
    ("Encava", "ENT-610", "Autobus", (2006, 2016), "215/75R17.5", "15W40"),
    ("Toyota", "Dyna", "Camion", (2008, 2019), "7.50R16", "15W40"),
]
COLORES = ["Blanco", "Gris plata", "Negro", "Rojo", "Azul", "Gris oscuro", "Beige", "Verde", "Vinotinto", "Dorado", "Blanco perla", "Naranja"]
LETRAS = "ABCDEFGHJKLMNPRSTUVWXYZ"


def dinero(valor):
    return Decimal(str(valor)).quantize(CENT, ROUND_HALF_UP)


def sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


class Generador:
    def __init__(self, args):
        self.args = args
        self.r = random.Random(args.semilla)
        self.productos, self.servicios = leer_catalogo(args.excel)
        self.eventos = []
        self.cedulas = set()
        self.placas = set()
        self.emails = set()
        self.credenciales = {}

    def evento(self, momento, funcion, *datos):
        self.eventos.append((momento, len(self.eventos), funcion, datos))

    def conectar(self, base=None):
        return pymysql.connect(host=self.args.host, port=self.args.puerto, user=self.args.usuario,
                               password=self.args.clave, database=base, charset="utf8mb4", autocommit=True,
                               cursorclass=pymysql.cursors.DictCursor)

    def instalar_esquema(self):
        from helpers.schema_loader import rewrite_database_names, split_statements
        mapa = {"db_transalca": self.args.transalca, "db_mantenimiento": self.args.mantenimiento}
        servidor = self.conectar()
        with servidor.cursor() as c:
            for base in (self.args.transalca, self.args.mantenimiento):
                c.execute(f"DROP DATABASE IF EXISTS `{base}`")
                c.execute(f"CREATE DATABASE `{base}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        servidor.close()
        for clave, base in (("mantenimiento", self.args.mantenimiento), ("transalca", self.args.transalca)):
            sql = (RAIZ / "db" / "instalacion" / f"db_{clave}_limpia.sql").read_text(encoding="utf-8")
            sql = rewrite_database_names(sql, mapa)
            con = self.conectar(base)
            with con.cursor() as c:
                c.execute("SET FOREIGN_KEY_CHECKS=0")
                for sentencia in split_statements(sql):
                    c.execute(sentencia)
                c.execute("SET FOREIGN_KEY_CHECKS=1")
            con.close()

    def momento(self, dia, hora_min=8, hora_max=17):
        return datetime(dia.year, dia.month, dia.day, self.r.randint(hora_min, hora_max), self.r.randint(0, 59), self.r.randint(0, 59))

    def dia_habil_aleatorio(self, desde, hasta):
        while True:
            dia = desde + timedelta(days=self.r.randint(0, max(0, (hasta - desde).days)))
            if dia.weekday() < 6:
                return dia

    def cedula(self, prefijo="V", minimo=6000000, maximo=32000000):
        while True:
            numero = self.r.randint(minimo, maximo)
            valor = f"{prefijo}-{numero}"
            if valor not in self.cedulas:
                self.cedulas.add(valor)
                return valor

    def telefono(self):
        return self.r.choice(["0414", "0424", "0412", "0416", "0426", "0422"]) + "".join(str(self.r.randint(0, 9)) for _ in range(7))

    def placa(self, carga=False):
        while True:
            if carga and self.r.random() < 0.5:
                valor = f"{self.r.choice(LETRAS)}{self.r.randint(10, 99)}{self.r.choice(LETRAS)}{self.r.choice(LETRAS)}{self.r.randint(1, 9)}{self.r.choice(LETRAS)}"
            elif self.r.random() < 0.8:
                valor = f"{self.r.choice(LETRAS)}{self.r.choice(LETRAS)}{self.r.randint(100, 999)}{self.r.choice(LETRAS)}{self.r.choice(LETRAS)}"
            else:
                valor = f"{self.r.choice(LETRAS)}{self.r.choice(LETRAS)}{self.r.choice(LETRAS)}{self.r.randint(10, 99)}{self.r.choice(LETRAS)}"
            if valor not in self.placas:
                self.placas.add(valor)
                return valor

    def correo(self, nombre, apellido, anio):
        n = sin_acentos(nombre.split(" ")[0]).lower()
        a = sin_acentos(apellido.split(" ")[0]).lower()
        estilos = [
            lambda: f"{n}.{a}@{self.r.choice(DOMINIOS)}",
            lambda: f"{n}{a}{str(anio)[-2:]}@{self.r.choice(DOMINIOS)}",
            lambda: f"{n[0]}{a}@{self.r.choice(DOMINIOS)}",
            lambda: f"{n}_{a}{self.r.randint(1, 99)}@{self.r.choice(DOMINIOS)}",
            lambda: f"{a}.{n}{anio}@{self.r.choice(DOMINIOS)}",
            lambda: f"{self.r.choice(APODOS)}_{a}{self.r.randint(1, 999)}@{self.r.choice(DOMINIOS)}",
            lambda: f"{n}.{a}.{self.r.choice(['taller', 'ventas', 'trabajo', 'personal', 'lara', 'bqto'])}@{self.r.choice(DOMINIOS)}",
            lambda: f"{self.r.choice(['soy', 'el', 'la', 'mi'])}{self.r.choice(APODOS)}{self.r.randint(10, 2009)}@{self.r.choice(DOMINIOS)}",
            lambda: f"{n[:3]}{a[:4]}{self.r.randint(100, 9999)}@{self.r.choice(DOMINIOS)}",
        ]
        pesos = [18, 14, 12, 10, 8, 7, 6, 5, 4]
        while True:
            valor = self.r.choices(estilos, weights=pesos)[0]()
            if valor not in self.emails:
                self.emails.add(valor)
                return valor

    def planificar_catalogo(self):
        contadores = {"Cauchos": 0, "Lubricantes": 0, "Baterias": 0}
        prefijos = {"Cauchos": "CAU", "Lubricantes": "LUB", "Baterias": "BAT"}
        for producto in self.productos:
            contadores[producto["categoria"]] += 1
            producto["codigo"] = f"{prefijos[producto['categoria']]}-{contadores[producto['categoria']]:04d}"
            if producto["existencias"] is None:
                producto["existencias"] = (self.r.choice([0, 2, 4, 6, 8, 10, 12, 15, 18, 24]), self.r.choice([0, 0, 2, 4, 5, 6, 8, 10, 12]))
            producto["vendido"] = [0, 0]
            producto["comprado"] = [0, 0]
        self.por_codigo = {p["codigo"]: p for p in self.productos}
        self.por_categoria = {}
        for p in self.productos:
            self.por_categoria.setdefault(p["categoria"], []).append(p)
        self.cauchos_por_medida = {}
        for p in self.por_categoria["Cauchos"]:
            medida = p["nombre"].split(" ")[1].upper()
            self.cauchos_por_medida.setdefault(medida, []).append(p)
            self.cauchos_por_medida.setdefault(medida.replace("LT", ""), []).append(p)
        self.servicios_plan = []
        duraciones = {"alineacion": "45 min", "montura": "15 min", "balanceo": "20 min", "rotacion": "30 min", "revision": "20 min", "reparacion": "30 min", "valvula": "10 min", "cambio": "40 min"}
        for i, s in enumerate(self.servicios, start=1):
            clave = sin_acentos(s["nombre"].split(" ")[0].lower())
            s["id"] = i
            s["duracion"] = duraciones.get(clave, "30 min")
            s["filtros"] = 1 if "aceite" in s["nombre"].lower() else 0
            s["descripcion"] = self.descripcion_servicio(s["nombre"])
        self.servicio_nombre = {sin_acentos(s["nombre"].lower()): s for s in self.servicios}

    def descripcion_servicio(self, nombre):
        n = nombre.lower()
        if n.startswith("alineacion"):
            return f"{nombre}. Alineacion computarizada de tren delantero con reporte de angulos."
        if n.startswith("montura"):
            return f"{nombre}. Desmontaje y montaje del caucho en el rin con revision de valvula."
        if n.startswith("balanceo"):
            return f"{nombre}. Balanceo con plomos para eliminar vibraciones en el volante."
        if n.startswith("rotacion"):
            return f"{nombre}. Rotacion de cauchos para un desgaste uniforme."
        if n.startswith("revision"):
            return f"{nombre}. Inspeccion de cauchos, presion y estado de la banda de rodamiento."
        if n.startswith("valvula"):
            return f"{nombre}. Suministro e instalacion de valvula."
        if "aceite" in n:
            return "Cambio de aceite de motor con filtro, revision de niveles y reseteo de mantenimiento."
        return f"{nombre}."

    def servicio(self, *claves):
        for clave in claves:
            for nombre, s in self.servicio_nombre.items():
                if nombre.startswith(clave):
                    return s
        return self.servicios[0]

    def planificar_tasas(self):
        self.tasas = {}
        dias = (FIN.date() - INICIO.date()).days
        bcv_ini, bcv_fin = 214.0, 484.74
        spread_ini, spread_fin = 1.21, 1.31
        id_tasa = 0
        ultimo = None
        for i in range(dias + 1):
            dia = INICIO.date() + timedelta(days=i)
            if dia.weekday() >= 5 and ultimo:
                self.tasas[dia] = ultimo
                continue
            t = i / dias
            bcv = bcv_ini * (bcv_fin / bcv_ini) ** t * (1 + self.r.uniform(-0.004, 0.004))
            spread = spread_ini + (spread_fin - spread_ini) * t + self.r.uniform(-0.02, 0.02)
            if i == dias:
                bcv, spread = bcv_fin, 635 / bcv_fin
            usdt = bcv * spread
            id_tasa += 1
            id_bcv = id_tasa
            id_tasa += 1
            ultimo = {"bcv": Decimal(f"{bcv:.4f}"), "usdt": Decimal(f"{usdt:.2f}"), "id_bcv": id_bcv, "id_usdt": id_tasa}
            self.tasas[dia] = ultimo
            self.evento(datetime(dia.year, dia.month, dia.day, 7, 5), self.insertar_tasa, dia, ultimo)

    def precio_tienda(self, base, dia):
        tasa = self.tasas[dia]
        factor = (tasa["usdt"] / tasa["bcv"]).quantize(Decimal("0.0000000001"), ROUND_HALF_UP)
        return dinero(Decimal(base) * factor)

    def planificar_personal(self):
        self.usuarios = [
            {"id": 2, "nombre": "Andres Eloy", "apellido": "Sequera", "cedula": "V-17654329", "email": "superusuario@transalcagroup.com", "telefono": "04245019922", "rol": 5, "clave": self.args.clave_superusuario, "alta": INICIO - timedelta(days=5)},
            {"id": 3, "nombre": "Mariangel", "apellido": "Colmenarez", "cedula": "V-24567813", "email": "vendedor@transalcagroup.com", "telefono": "04145098765", "rol": 2, "clave": self.args.clave_vendedor, "alta": INICIO - timedelta(days=4)},
            {"id": 4, "nombre": "Rafael Antonio", "apellido": "Pernalete", "cedula": "V-19876234", "email": "encargado@transalcagroup.com", "telefono": "04125067789", "rol": 6, "clave": self.args.clave_encargado, "alta": INICIO - timedelta(days=4)},
        ]
        for u in self.usuarios:
            self.cedulas.add(u["cedula"])
            self.emails.add(u["email"])
            self.credenciales[u["email"]] = u["clave"]
            self.evento(u["alta"], self.insertar_usuario_personal, u)
        self.personal = {"admin": 1, "vendedor": 3, "encargado": 4}

    def planificar_clientes(self):
        self.clientes = []
        naturales = TOTAL_CLIENTES - TOTAL_EMPRESAS
        siguiente_usuario = 5
        for i in range(naturales):
            mujer = self.r.random() < 0.38
            nombre = self.r.choice(NOMBRES_M if mujer else NOMBRES_H)
            segundo = self.r.choice(SEGUNDOS_M if mujer else SEGUNDOS_H)
            if segundo and segundo != nombre and self.r.random() < 0.45:
                nombre = f"{nombre} {segundo}"
            apellido = f"{self.r.choice(APELLIDOS)} {self.r.choice(APELLIDOS)}" if self.r.random() < 0.3 else self.r.choice(APELLIDOS)
            extranjero = self.r.random() < 0.06
            cedula = self.cedula("E" if extranjero else "V", 80000000 if extranjero else 5500000, 89999999 if extranjero else 31500000)
            anio = self.r.randint(1962, 2004)
            alta = self.momento(self.dia_habil_aleatorio(INICIO.date(), FIN.date() - timedelta(days=3)), 8, 20)
            if i < 18:
                alta = self.momento(self.dia_habil_aleatorio(INICIO.date(), INICIO.date() + timedelta(days=20)))
            en_linea = self.r.random() < 0.58
            cliente = {
                "tipo": "natural", "cedula": cedula, "nombre": nombre, "apellido": apellido,
                "email": self.correo(nombre, apellido, anio), "telefono": self.telefono(),
                "direccion": f"{self.r.choice(ZONAS)}, calle {self.r.randint(1, 60)}, casa {self.r.choice(['', 'Nro. '])}{self.r.randint(1, 120)}",
                "alta": alta, "en_linea": en_linea, "usuario_id": None,
                "ip": f"190.{self.r.choice([6, 36, 72, 77, 120, 142, 153, 198, 202, 204, 205])}.{self.r.randint(1, 254)}.{self.r.randint(2, 254)}",
                "frecuencia": self.r.choices(["nuevo", "ocasional", "regular", "frecuente"], weights=[12, 38, 34, 16])[0],
            }
            if self.r.random() < 0.08:
                cliente["email"] = None if not en_linea else cliente["email"]
            if en_linea:
                cliente["usuario_id"] = siguiente_usuario
                siguiente_usuario += 1
            self.clientes.append(cliente)
        for rif, razon, sector, limite, dias in EMPRESAS:
            self.cedulas.add(rif)
            palabras = [w for w in sin_acentos(razon).lower().replace(".", "").split(" ") if w not in ("de", "del", "el", "la", "los", "las", "y", "ca", "rl", "c", "a")]
            dominio = "".join(palabras[:2]) if len(palabras[0]) < 10 else palabras[0]
            alta = self.momento(self.dia_habil_aleatorio(INICIO.date(), INICIO.date() + timedelta(days=110)))
            empresa = {
                "tipo": "juridica", "cedula": rif, "nombre": razon, "apellido": None,
                "email": self.r.choice([f"administracion@{dominio}.com", f"compras@{dominio}.com.ve", f"{dominio}.flota@gmail.com", f"gerencia.{dominio}@hotmail.com"]),
                "telefono": self.telefono(), "direccion": f"{self.r.choice(['Zona Industrial I', 'Zona Industrial II', 'Av. Venezuela', 'Av. Libertador', 'Av. Lara', 'Carretera Panamericana'])}, {self.r.choice(['Barquisimeto', 'Cabudare', 'Barquisimeto', 'Quibor'])}, Lara",
                "alta": alta, "en_linea": False, "usuario_id": None, "sector": sector, "limite": limite, "dias": dias,
                "ip": "10.0.0.15", "frecuencia": "empresa",
            }
            self.emails.add(empresa["email"])
            self.clientes.append(empresa)
        self.clientes.sort(key=lambda c: c["alta"])
        for c in self.clientes:
            if c["en_linea"]:
                self.credenciales.setdefault("clientes", self.args.clave_clientes)
            self.evento(c["alta"], self.insertar_cliente, c)

    def vehiculo_para(self, cliente, carga=False):
        marca, modelo, tipo, (a1, a2), medida, aceite = self.r.choice(VEHICULOS_CARGA if carga else VEHICULOS_LIVIANOS)
        anio = self.r.randint(a1, a2)
        edad = max(1, 2026 - anio)
        km = int(edad * self.r.randint(9000, 22000) * (1.6 if carga else 1))
        alta = cliente["alta"] + timedelta(minutes=self.r.randint(3, 60 * 24 * 20))
        if alta > FIN:
            alta = cliente["alta"] + timedelta(minutes=10)
        return {
            "placa": self.placa(carga), "marca": marca, "modelo": modelo, "anio": anio, "tipo": tipo,
            "color": self.r.choice(COLORES), "combustible": "gasoil" if carga or (tipo == "Pickup" and self.r.random() < 0.25) else "gasolina",
            "km": km, "medida": medida, "aceite": aceite, "cliente": cliente, "alta": alta, "carga": carga,
            "cauchos": [],
        }

    def planificar_vehiculos(self):
        self.vehiculos = []
        for c in self.clientes:
            if c["tipo"] == "juridica":
                carga = c["sector"] in ("Transporte de carga", "Construccion", "Servicios petroleros", "Agropecuario", "Distribucion de alimentos", "Manufactura")
                cantidad = self.r.randint(2, 6)
                flota = [self.vehiculo_para(c, carga and self.r.random() < 0.7) for _ in range(cantidad)]
            else:
                cantidad = self.r.choices([0, 1, 2, 3], weights=[10, 62, 23, 5])[0]
                flota = [self.vehiculo_para(c) for _ in range(cantidad)]
            c["vehiculos"] = flota
            self.vehiculos.extend(flota)

    def programar_vehiculos(self):
        for v in self.vehiculos:
            self.evento(max(v["alta"], v["cliente"]["alta"] + timedelta(minutes=1)), self.insertar_vehiculo, v)

    def caucho_para(self, medida):
        opciones = self.cauchos_por_medida.get(medida.upper())
        if opciones:
            return self.r.choice(opciones)
        rin = medida.upper().split("R")[-1]
        cercanos = [p for p in self.por_categoria["Cauchos"] if p["nombre"].split(" ")[1].upper().endswith("R" + rin)]
        return self.r.choice(cercanos or self.por_categoria["Cauchos"])

    def aceite_para(self, viscosidad, diesel=False):
        opciones = [p for p in self.por_categoria["Lubricantes"] if viscosidad in p["nombre"].upper() and "PAILA" not in p["nombre"].upper() and "GARRAFA" not in p["nombre"].upper()]
        if diesel and self.r.random() < 0.4:
            pesados = [p for p in self.por_categoria["Lubricantes"] if "PAILA" in p["nombre"].upper() or "DIESEL" in p["descripcion"].upper()]
            if pesados:
                return self.r.choice(pesados)
        return self.r.choice(opciones or self.por_categoria["Lubricantes"])

    def bateria(self):
        return self.r.choice(self.por_categoria["Baterias"])

    def armar_orden(self, cliente, vehiculo, dia):
        lineas = []
        servicios = []
        if cliente["tipo"] == "juridica":
            tipo = self.r.choices(["flota_cauchos", "flota_aceite", "bateria", "mixta"], weights=[45, 25, 10, 20])[0]
        else:
            tipo = self.r.choices(["aceite", "cauchos_par", "cauchos_juego", "bateria", "servicio", "suelto"], weights=[34, 18, 16, 10, 10, 12])[0]
            if not vehiculo and tipo not in ("suelto", "bateria"):
                tipo = "suelto"
        if tipo == "aceite":
            aceite = self.aceite_para(vehiculo["aceite"])
            lineas.append((aceite, self.r.choice([4, 4, 5, 5, 6])))
            if self.r.random() < 0.55:
                servicios.append((self.servicio("cambio de aceite"), 1))
        elif tipo in ("cauchos_par", "cauchos_juego"):
            cantidad = 2 if tipo == "cauchos_par" else 4
            lineas.append((self.caucho_para(vehiculo["medida"]), cantidad))
            camioneta = vehiculo["tipo"] in ("Camioneta", "Pickup")
            if self.r.random() < 0.85:
                servicios.append((self.servicio("montura camioneta" if camioneta else "montura automovil"), cantidad))
            if self.r.random() < 0.75:
                servicios.append((self.servicio("balanceo camioneta" if camioneta else "balanceo automovil"), cantidad))
            if self.r.random() < 0.5:
                servicios.append((self.servicio("alineacion camioneta peq" if camioneta else "alineacion automovil"), 1))
            if self.r.random() < 0.3:
                servicios.append((self.servicio("valvula tr413 n"), cantidad))
        elif tipo == "bateria":
            lineas.append((self.bateria(), 1))
        elif tipo == "servicio":
            camioneta = vehiculo["tipo"] in ("Camioneta", "Pickup")
            servicios.append((self.servicio("alineacion camioneta grande" if camioneta else "alineacion automovil"), 1))
            if self.r.random() < 0.6:
                servicios.append((self.servicio("rotacion camioneta" if camioneta else "rotacion automovil"), 1))
            if self.r.random() < 0.3:
                servicios.append((self.servicio("reparacion sencilla"), 1))
        elif tipo == "suelto":
            if self.r.random() < 0.7:
                lineas.append((self.aceite_para(self.r.choice(["15W40", "20W50", "5W30", "10W30"])), self.r.choice([1, 1, 2, 4])))
            else:
                lineas.append((self.r.choice(self.por_categoria["Lubricantes"]), 1))
        elif tipo == "flota_cauchos":
            flota = [v for v in cliente["vehiculos"]] or [vehiculo]
            elegido = self.r.choice(flota)
            lineas.append((self.caucho_para(elegido["medida"]), self.r.choice([4, 6, 6, 8, 10, 12])))
            vehiculo = elegido
            if self.r.random() < 0.6:
                servicios.append((self.servicio("montura camion (16", "montura camioneta"), lineas[0][1]))
            if self.r.random() < 0.4:
                servicios.append((self.servicio("balanceo dinamico camion (16", "balanceo camioneta"), lineas[0][1]))
            if self.r.random() < 0.35:
                servicios.append((self.servicio("alineacion camion (16", "alineacion camioneta grande"), 1))
        elif tipo == "flota_aceite":
            flota = cliente["vehiculos"] or [vehiculo]
            elegido = self.r.choice(flota)
            vehiculo = elegido
            aceite = self.aceite_para(elegido["aceite"], diesel=elegido["combustible"] == "gasoil")
            cantidad = 1 if "PAILA" in aceite["nombre"].upper() else self.r.choice([8, 10, 12, 15, 20])
            lineas.append((aceite, cantidad))
            if self.r.random() < 0.4:
                servicios.append((self.servicio("cambio de aceite"), self.r.randint(1, min(3, len(flota)))))
        elif tipo == "mixta":
            flota = cliente["vehiculos"] or [vehiculo]
            elegido = self.r.choice(flota)
            vehiculo = elegido
            lineas.append((self.caucho_para(elegido["medida"]), self.r.choice([2, 4])))
            lineas.append((self.aceite_para(elegido["aceite"]), self.r.choice([5, 10])))
            if self.r.random() < 0.5:
                lineas.append((self.bateria(), 1))
        return tipo, lineas, servicios, vehiculo

    def planificar_ordenes(self):
        self.ordenes = []
        metodos_usd = [4, 5, 6]
        metodos_bs = [1, 2, 3]
        for c in self.clientes:
            if c["tipo"] == "juridica":
                cantidad = self.r.randint(3, 11)
            else:
                cantidad = {"nuevo": self.r.randint(0, 1), "ocasional": self.r.randint(1, 3), "regular": self.r.randint(2, 5), "frecuente": self.r.randint(5, 9)}[c["frecuencia"]]
            if c["alta"] > FIN - timedelta(days=12):
                cantidad = min(cantidad, 1)
            desde = c["alta"].date()
            for _ in range(cantidad):
                dia = self.dia_habil_aleatorio(desde, FIN.date())
                instante = self.momento(dia, 8, 18)
                if instante < c["alta"]:
                    instante = c["alta"] + timedelta(minutes=self.r.randint(20, 240))
                if instante > FIN:
                    continue
                vehiculos = [v for v in c["vehiculos"] if v["alta"] <= instante]
                vehiculo = self.r.choice(vehiculos) if vehiculos else None
                tipo, lineas, servicios, vehiculo = self.armar_orden(c, vehiculo, dia)
                if not lineas and not servicios:
                    continue
                if vehiculo and vehiculo["alta"] >= instante:
                    vehiculo["alta"] = max(c["alta"] + timedelta(minutes=2), instante - timedelta(minutes=self.r.randint(15, 90)))
                if c["tipo"] == "juridica":
                    metodo = 7 if self.r.random() < 0.55 else self.r.choice(metodos_usd + metodos_bs)
                else:
                    metodo = self.r.choices(metodos_bs + metodos_usd, weights=[34, 16, 14, 18, 10, 8])[0]
                en_linea = c["en_linea"] and metodo not in (3, 4) and self.r.random() < 0.8
                sucursal = 1 if self.r.random() < 0.62 else 2
                antiguedad = (FIN - instante).days
                if antiguedad <= 2:
                    estado = self.r.choices(["pendiente", "aprobada", "rechazada"], weights=[55, 40, 5])[0]
                else:
                    estado = self.r.choices(["aprobada", "rechazada", "cancelada"], weights=[91, 5, 4])[0]
                if metodo in (3, 4):
                    estado = "aprobada" if antiguedad > 0 or self.r.random() < 0.8 else "pendiente"
                self.ordenes.append({
                    "cliente": c, "vehiculo": vehiculo, "instante": instante, "tipo": tipo, "lineas": lineas,
                    "servicios": servicios, "metodo": metodo, "en_linea": en_linea, "sucursal": sucursal, "estado": estado,
                })
        self.ordenes.sort(key=lambda o: o["instante"])
        for numero, orden in enumerate(self.ordenes, start=1):
            orden["id"] = numero
            orden["dia"] = orden["instante"].date()
            tasa = self.tasas[orden["dia"]]
            moneda = METODOS_PAGO[orden["metodo"] - 1][2]
            total = Decimal("0")
            orden["detalle_p"] = []
            orden["detalle_s"] = []
            for producto, cantidad in orden["lineas"]:
                precio = self.precio_tienda(producto["precio"], orden["dia"])
                if moneda == "bs":
                    precio = dinero(precio * tasa["bcv"])
                orden["detalle_p"].append((producto, cantidad, precio))
                total += precio * cantidad
            for servicio, cantidad in orden["servicios"]:
                precio = self.precio_tienda(servicio["precio"], orden["dia"])
                if moneda == "bs":
                    precio = dinero(precio * tasa["bcv"])
                orden["detalle_s"].append((servicio, cantidad, precio))
                total += precio * cantidad
            orden["total"] = dinero(total)
            orden["moneda"] = moneda
            orden["tasa_id"] = tasa["id_bcv"]
            orden["tipo_pago"] = "credito" if orden["metodo"] == 7 else "contado"
            if orden["estado"] == "aprobada":
                for producto, cantidad, _ in orden["detalle_p"]:
                    producto["vendido"][orden["sucursal"] - 1] += cantidad
            self.evento(orden["instante"], self.insertar_orden, orden)
            if orden["estado"] != "pendiente":
                retardo = timedelta(minutes=self.r.randint(5, 50)) if orden["metodo"] in (3, 4) else timedelta(minutes=self.r.randint(25, 60 * 26))
                momento = min(orden["instante"] + retardo, FIN)
                orden["resuelta"] = momento
                self.evento(momento, self.resolver_orden, orden)

    def planificar_creditos(self):
        self.creditos = []
        for orden in self.ordenes:
            if orden["tipo_pago"] != "credito" or orden["estado"] != "aprobada":
                continue
            inicio = orden["dia"]
            vence = inicio + timedelta(days=orden["cliente"]["dias"])
            credito = {"orden": orden, "inicio": inicio, "vence": vence, "pagos": [], "estado": "activo"}
            hoy = FIN.date()
            suerte = self.r.random()
            if vence < hoy and suerte < 0.78 or vence >= hoy and suerte < 0.25:
                partes = self.r.choice([1, 1, 2, 3])
                restante = orden["total"]
                for i in range(partes):
                    monto = restante if i == partes - 1 else dinero(orden["total"] / partes)
                    restante -= monto
                    tope = min(hoy, vence + timedelta(days=self.r.randint(-5, 6)))
                    dia_pago = self.dia_habil_aleatorio(inicio + timedelta(days=2), max(inicio + timedelta(days=3), tope))
                    credito["pagos"].append((self.momento(dia_pago), monto, "Abono por transferencia" if i < partes - 1 else "Pago total del credito"))
                credito["pagos"].sort()
                credito["estado"] = "pagado"
            elif vence < hoy:
                credito["estado"] = "vencido"
                if self.r.random() < 0.5:
                    dia_pago = self.dia_habil_aleatorio(inicio + timedelta(days=2), min(hoy, vence))
                    credito["pagos"].append((self.momento(dia_pago), dinero(orden["total"] * Decimal("0.4")), "Abono parcial"))
            self.creditos.append(credito)
            for momento, monto, nota in credito["pagos"]:
                self.evento(momento, self.insertar_pago_credito, credito, monto, nota)

    def planificar_servicio_mecanico(self):
        self.trabajos = []
        candidatas = [o for o in self.ordenes if o["detalle_s"] and o["vehiculo"] and o["estado"] in ("aprobada", "pendiente")]
        self.r.shuffle(candidatas)
        elegidas = sorted(candidatas[:46], key=lambda o: o["instante"])
        especialistas = {"alineacion": "V-15432876", "balanceo": "V-15432876", "montura": "V-18765432", "rotacion": "V-18765432", "valvula": "V-18765432", "cambio": "V-20456789", "reparacion": "V-12987654", "revision": "V-12987654"}
        for orden in elegidas:
            servicio, _, precio = orden["detalle_s"][0]
            clave = sin_acentos(servicio["nombre"].split(" ")[0].lower())
            mecanico = especialistas.get(clave, self.r.choice([m[1] for m in MECANICOS]))
            if self.r.random() < 0.2:
                mecanico = self.r.choice([m[1] for m in MECANICOS])
            antiguedad = (FIN - orden["instante"]).days
            if orden["estado"] == "pendiente":
                estado = "pendiente"
            elif antiguedad <= 1:
                estado = self.r.choice(["asignado", "en_proceso"])
            elif antiguedad <= 4:
                estado = self.r.choice(["asignado", "en_proceso", "completado", "completado"])
            else:
                estado = "completado" if self.r.random() < 0.94 else "cancelado"
            inicio = orden.get("resuelta", orden["instante"]) + timedelta(minutes=self.r.randint(10, 90))
            if inicio > FIN:
                inicio = FIN
            trabajo = {"id": len(self.trabajos) + 1, "orden": orden, "servicio": servicio, "precio": precio, "mecanico": mecanico if estado != "pendiente" else None,
                       "estado": estado, "inicio": inicio, "vehiculo": orden["vehiculo"]}
            self.trabajos.append(trabajo)
            self.evento(inicio, self.insertar_trabajo, trabajo)

    def planificar_compras(self):
        self.compras = []
        for producto in self.productos:
            for i in range(2):
                inicial = producto["existencias"][i] + producto["vendido"][i]
                producto["inicial"] = producto.get("inicial", [0, 0])
                producto["inicial"][i] = inicial
        meses = [date(2026, m, d) for m, d in ((6, 20), (7, 9), (7, 28), (8, 18), (9, 8), (9, 29), (10, 14), (10, 30), (11, 13), (11, 26))]
        for n, dia in enumerate(meses):
            proveedor = PROVEEDORES[n % len(PROVEEDORES)]
            categorias = proveedor[6]
            sucursal = 1 if n % 3 else 2
            candidatos = [p for p in self.productos if p["categoria"] in categorias and p["inicial"][sucursal - 1] >= 2]
            self.r.shuffle(candidatos)
            lineas = []
            for p in candidatos[: self.r.randint(4, 9)]:
                cantidad = min(p["inicial"][sucursal - 1] - 1, self.r.choice([2, 4, 6, 8, 10, 12]))
                if cantidad <= 0:
                    continue
                costo = dinero(Decimal(p["precio"]) * Decimal(str(self.r.uniform(0.62, 0.78))))
                p["inicial"][sucursal - 1] -= cantidad
                lineas.append((p, cantidad, costo))
            if not lineas:
                continue
            estado = "pendiente" if dia > FIN.date() - timedelta(days=8) else "comprado"
            compra = {"id": len(self.compras) + 1, "proveedor": proveedor, "sucursal": sucursal, "instante": self.momento(dia, 9, 15), "lineas": lineas, "estado": estado}
            if estado == "pendiente":
                for p, cantidad, _ in lineas:
                    p["inicial"][sucursal - 1] += cantidad
            self.compras.append(compra)
            self.evento(compra["instante"], self.insertar_compra, compra)

    def planificar_extras(self):
        self.promociones = [
            {"id": 1, "nombre": "Tarjeta Lubricacion Transalca", "descripcion": "Acumula un punto por cada cambio de aceite. Al completar 5 puntos el siguiente cambio de aceite es gratis.", "tipo": "puntos", "puntos": 5, "recompensa": "Cambio de aceite gratis", "inicio": date(2026, 6, 15), "fin": date(2027, 6, 15), "estado": 1},
            {"id": 2, "nombre": "Balanceo gratis por juego de cauchos", "descripcion": "Por la compra de 4 cauchos el balanceo de las cuatro ruedas no tiene costo.", "tipo": "gratis", "puntos": 0, "recompensa": "Balanceo de 4 ruedas", "inicio": date(2026, 8, 1), "fin": date(2026, 12, 31), "estado": 1},
            {"id": 3, "nombre": "Diciembre electrico: 10% en baterias", "descripcion": "Descuento del 10% en baterias seleccionadas durante el mes de diciembre.", "tipo": "porcentaje", "puntos": 0, "recompensa": "10% de descuento", "inicio": date(2026, 12, 1), "fin": date(2026, 12, 31), "estado": 1},
            {"id": 4, "nombre": "Vuelta al cole: rotacion gratis", "descripcion": "Rotacion de cauchos gratis con cualquier servicio de alineacion.", "tipo": "gratis", "puntos": 0, "recompensa": "Rotacion gratis", "inicio": date(2026, 9, 1), "fin": date(2026, 9, 30), "estado": 0},
        ]
        for p in self.promociones:
            self.evento(datetime(p["inicio"].year, p["inicio"].month, p["inicio"].day, 8, 30) - timedelta(days=2), self.insertar_promocion, p)
        aceite_clientes = {}
        for o in self.ordenes:
            if o["estado"] == "aprobada" and any("aceite" in s["nombre"].lower() for s, _, _ in o["detalle_s"]) and o["cliente"]["tipo"] == "natural" and o["dia"] >= date(2026, 6, 15):
                aceite_clientes.setdefault(o["cliente"]["cedula"], []).append(o)
        self.tarjetas = []
        for cedula, ordenes in aceite_clientes.items():
            tarjeta = {"id": len(self.tarjetas) + 1, "cedula": cedula, "ordenes": ordenes}
            self.tarjetas.append(tarjeta)
            self.evento(ordenes[0]["instante"] + timedelta(minutes=75), self.insertar_tarjeta, tarjeta)
        self.qrs = [
            {"tipo": 2, "utilidad": "promocion", "ref": 1, "momento": datetime(2026, 6, 14, 10, 12), "nota": "QR de mostrador para sumar puntos de lubricacion"},
            {"tipo": 2, "utilidad": "promocion", "ref": 2, "momento": datetime(2026, 7, 31, 16, 40), "nota": "QR de la promocion de balanceo"},
            {"tipo": 0, "utilidad": "info", "ref": None, "momento": datetime(2026, 6, 3, 9, 20), "nota": "Horario: lunes a sabado de 8:00 am a 6:00 pm"},
            {"tipo": 3, "utilidad": "servicio", "ref": self.servicio("alineacion automovil")["id"], "momento": datetime(2026, 8, 5, 11, 5), "nota": "Agenda tu alineacion"},
        ]
        for q in self.qrs:
            self.evento(q["momento"], self.insertar_qr, q)
        asuntos = [
            ("Consulta por cauchos para mi camioneta", "Buenas tardes, queria saber si tienen disponible la medida 265/70R17 en marca Powertrac y cuanto cuesta el juego con montura.", "media", "general"),
            ("No me aparece el pago que hice", "Hice un pago movil por la orden y todavia aparece pendiente, adjunto la referencia en la orden.", "alta", "orden"),
            ("Factura con RIF de la empresa", "Necesitamos que la factura salga a nombre de la empresa con el RIF, por favor indicar como hacerlo.", "media", "orden"),
            ("Ruido despues del balanceo", "Despues del balanceo siento una vibracion a partir de 80 km/h, me gustaria que lo revisaran.", "alta", "general"),
            ("Disponibilidad de bateria 1100 amp", "Tienen bateria de 1100 amperios para un camion Ford Cargo? Es urgente.", "critica", "general"),
            ("Cambio de fecha de mi cita", "Tenia la alineacion para el sabado pero no puedo ir, se puede pasar para el lunes?", "baja", "general"),
            ("Credito para la flota", "Queremos ampliar la linea de credito porque vamos a cambiar los cauchos de toda la flota este mes.", "media", "general"),
            ("Aceite equivocado en la orden", "Pedi 20W50 y en el resumen salio 15W40, por favor corregir antes de despachar.", "alta", "orden"),
            ("Garantia de caucho", "Uno de los cauchos que compre hace dos meses presenta un chichon en el lateral, como hago valer la garantia?", "alta", "general"),
            ("Pregunta por horario de diciembre", "Van a trabajar el 24 y 31 de diciembre? Necesito hacer el cambio de aceite antes de viajar.", "baja", "general"),
            ("Recomendacion de aceite", "Mi carro es un Corolla 2014 con 180 mil km, que aceite me recomiendan?", "baja", "general"),
            ("No puedo subir el comprobante", "Al subir la foto del comprobante me da error, ya lo intente varias veces.", "media", "orden"),
            ("Solicitud de presupuesto", "Por favor enviar presupuesto de 6 cauchos 7.50R16 con montura para dos camiones.", "media", "general"),
        ]
        con_orden = [o for o in self.ordenes if o["cliente"]["en_linea"]]
        self.tickets = []
        for i, (asunto, texto, prioridad, ref) in enumerate(asuntos):
            orden = self.r.choice(con_orden)
            momento = orden["instante"] + timedelta(hours=self.r.randint(1, 40))
            if momento > FIN:
                momento = FIN - timedelta(hours=self.r.randint(2, 30))
            cliente = orden["cliente"]
            if "flota" in asunto.lower() or "rif" in asunto.lower() or "camion" in texto.lower():
                empresas = [c for c in self.clientes if c["tipo"] == "juridica"]
                cliente = self.r.choice(empresas)
            antiguedad = (FIN - momento).days
            estado = "cerrado" if antiguedad > 20 else "resuelto" if antiguedad > 6 else self.r.choice(["abierto", "en_revision", "espera_cliente", "resuelto"])
            ticket = {"id": i + 1, "cliente": cliente, "asunto": asunto, "texto": texto, "prioridad": prioridad, "ref": ref,
                      "ref_id": str(orden["id"]) if ref == "orden" and cliente is orden["cliente"] else None, "momento": momento, "estado": estado}
            if ticket["ref"] == "orden" and not ticket["ref_id"]:
                ticket["ref"] = "general"
            self.tickets.append(ticket)
            self.evento(momento, self.insertar_ticket, ticket)
        self.carritos = []
        activos = [c for c in self.clientes if c["en_linea"]]
        for c in self.r.sample(activos, 5):
            producto = self.r.choice(self.productos)
            self.carritos.append((c, producto, self.r.choice([1, 2, 4])))
        for c, producto, cantidad in self.carritos:
            self.evento(FIN - timedelta(hours=self.r.randint(1, 40)), self.insertar_carrito, c, producto, cantidad)
        self.planificar_ingresos()

    def planificar_ingresos(self):
        dia = INICIO.date()
        while dia <= FIN.date():
            if dia.weekday() < 6:
                for uid, prob in ((1, 0.55), (3, 0.92), (4, 0.8), (2, 0.08)):
                    if self.r.random() < prob:
                        self.evento(self.momento(dia, 7, 9), self.insertar_ingreso, uid, None)
            dia += timedelta(days=1)

    def ejecutar(self):
        self.planificar_catalogo()
        self.planificar_tasas()
        self.planificar_personal()
        self.planificar_clientes()
        self.planificar_vehiculos()
        self.planificar_ordenes()
        self.programar_vehiculos()
        self.planificar_creditos()
        self.planificar_servicio_mecanico()
        self.planificar_compras()
        self.planificar_extras()
        self.instalar_esquema()
        self.t = self.conectar(self.args.transalca)
        self.m = self.conectar(self.args.mantenimiento)
        self.cargar_base()
        self.eventos.sort(key=lambda e: (e[0], e[1]))
        inicio = time.time()
        for momento, _, funcion, datos in self.eventos:
            self.reloj(momento)
            funcion(*datos)
        self.reloj(FIN)
        self.cerrar()
        print(f"eventos: {len(self.eventos)} en {time.time() - inicio:.1f}s")

    def reloj(self, momento, usuario=1, ip="10.0.0.15"):
        marca = momento.timestamp()
        for con in (self.t, self.m):
            with con.cursor() as c:
                c.execute("SET TIMESTAMP = %s", (marca,))
                c.execute("SET @current_usuario_id = %s, @current_ip = %s", (usuario, ip))
        self.ahora = momento

    def actor(self, usuario, ip="10.0.0.15"):
        for con in (self.t, self.m):
            with con.cursor() as c:
                c.execute("SET @current_usuario_id = %s, @current_ip = %s", (usuario, ip))

    def ejecutar_t(self, sql, datos=()):
        with self.t.cursor() as c:
            c.execute(sql, datos)
            return c.lastrowid

    def ejecutar_m(self, sql, datos=()):
        with self.m.cursor() as c:
            c.execute(sql, datos)
            return c.lastrowid

    def bitacora(self, usuario, accion, modulo, descripcion, ip="10.0.0.15"):
        self.ejecutar_m("INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip, fecha) VALUES (%s,%s,%s,%s,%s,%s)",
                        (usuario, accion, modulo, descripcion, ip, self.ahora))

    def cargar_base(self):
        self.reloj(INICIO - timedelta(days=7))
        self.ejecutar_m("DELETE FROM bitacora")
        self.cedula_admin = self.consultar_m("SELECT cedula FROM usuarios WHERE id = 1")[0]["cedula"]
        self.ejecutar_m("INSERT INTO roles (id, nombre, descripcion, estado) VALUES (5, 'Superusuario', 'Acceso total al sistema, unico con gestion de modulos', 1), (6, 'Encargado', 'Gestion operativa de la tienda sin administracion de usuarios ni del sistema', 1) ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), descripcion = VALUES(descripcion), estado = 1")
        self.ejecutar_m("UPDATE roles SET descripcion = 'Acceso total a la operacion del negocio' WHERE id = 1")
        self.ejecutar_m("UPDATE roles SET descripcion = 'Ventas, clientes, pagos y consulta de inventario' WHERE id = 2")
        self.ejecutar_m("DELETE FROM permisos")
        modulos = [r["nombre_modulo"] for r in self.consultar_m("SELECT nombre_modulo FROM modulos ORDER BY id_modulo")]
        sistema = {"usuarios", "roles", "modulos", "respaldos", "mantenimiento"}
        vendedor = {
            "dashboard": "0100", "clientes": "1110", "empresas": "1110", "vehiculos": "1110", "productos": "0100", "categorias": "0100",
            "marcas": "0100", "stock": "0100", "sucursales": "0100", "servicios": "0100", "servicio_mecanico": "1110",
            "creditos": "1110", "pagos": "1110", "metodos_pago": "0100", "promociones": "0100", "qr": "0100", "escaner": "1110",
            "ordenes": "1110", "reportes": "0100", "perfil": "0110", "guia": "0100", "notificaciones": "0110", "bitacora_vehiculo": "1110",
            "tasas_avanzadas": "0100",
        }
        permisos = []
        for modulo in modulos:
            permisos.append((5, modulo, 1, 1, 1, 1))
            if modulo != "modulos":
                permisos.append((1, modulo, 1, 1, 1, 1))
            if modulo not in sistema:
                borrar = 0 if modulo in ("sucursales", "metodos_pago", "tasas_avanzadas", "bitacora", "comisiones") else 1
                permisos.append((6, modulo, 1, 1, 1, borrar))
            if modulo in vendedor:
                v = vendedor[modulo]
                permisos.append((2, modulo, int(v[0]), int(v[1]), int(v[2]), int(v[3])))
        for modulo, crud in (("bitacora_vehiculo", "1110"), ("notificaciones", "0110"), ("tickets", "1100"), ("vehiculos", "1110"), ("perfil", "0110")):
            permisos.append((3, modulo, *map(int, crud)))
        for modulo, crud in (("bitacora_vehiculo", "1110"), ("comisiones", "0100"), ("mecanicos", "0100"), ("notificaciones", "0110"), ("ordenes", "0100"), ("servicios", "0100"), ("servicio_mecanico", "0110"), ("tickets", "0110"), ("vehiculos", "0100"), ("perfil", "0110")):
            permisos.append((4, modulo, *map(int, crud)))
        for p in permisos:
            self.ejecutar_m("INSERT INTO permisos (rol_id, modulo, crear, leer, actualizar, eliminar) VALUES (%s,%s,%s,%s,%s,%s)", p)
        self.ejecutar_t("UPDATE configuracion SET valor = %s WHERE clave = 'direccion_empresa'", (SUCURSALES[0][2],))
        self.ejecutar_t("UPDATE configuracion SET valor = 'J-50188321-4' WHERE clave = 'rif_empresa'")
        self.ejecutar_t("UPDATE configuracion SET valor = '0424-5013344' WHERE clave = 'telefono_empresa'")
        self.ejecutar_t("UPDATE configuracion SET valor = 'Transalca Group C.A.' WHERE clave = 'nombre_empresa'")
        for clave, valor in (("horario_atencion", "de lunes a viernes de 8:00 a.m. a 5:30 p.m. y los sabados de 8:00 a.m. a 1:00 p.m."),
                             ("politica_garantia", "Los cauchos y baterias tienen garantia contra defectos de fabrica segun la marca; las baterias cuentan con garantia de 6 a 12 meses."),
                             ("politica_envios", "Las compras se retiran en la sucursal elegida. Para pedidos de flota coordinamos la entrega con la empresa.")):
            self.ejecutar_t("INSERT INTO configuracion (clave, valor) VALUES (%s,%s) ON DUPLICATE KEY UPDATE valor = VALUES(valor)", (clave, valor))
        for s in SUCURSALES:
            self.ejecutar_t("INSERT INTO sucursales (id_sucursal, nombre_sucursal, direccion_sucursal, telefono_sucursal, email_sucursal, estado) VALUES (%s,%s,%s,%s,%s,1)", s)
        for nombre, desc, img in (("Cauchos", "Cauchos para vehiculos livianos, camionetas y carga pesada.", "product-default-tire.png"),
                                  ("Lubricantes", "Aceites de motor, transmision e hidraulicos.", "product-default-lubricant.png"),
                                  ("Baterias", "Baterias automotrices libres de mantenimiento.", "product-default-battery.png")):
            self.ejecutar_t("INSERT INTO categorias (nombre_categoria, descripcion_categoria, imagen_categoria, estado) VALUES (%s,%s,%s,1)", (nombre, desc, img))
        for marca in sorted({p["marca"] for p in self.productos}):
            self.ejecutar_t("INSERT INTO marcas (nombre_marca, descripcion_marca, estado) VALUES (%s,%s,1)", (marca, f"Productos marca {marca.title()}"))
        for rif_prefijo, rif, nombre, tel, email, direccion, _ in PROVEEDORES:
            self.ejecutar_t("INSERT INTO proveedores (rif_proveedor, rif_prefijo, nombre_proveedor, telefono_proveedor, email_proveedor, direccion_proveedor, estado) VALUES (%s,%s,%s,%s,%s,%s,1)",
                            (rif, rif_prefijo, nombre, tel, email, direccion))
        for p in self.productos:
            self.ejecutar_t("INSERT INTO productos (codigo, nombre_producto, descripcion_producto, precio_producto, categoria, marca, imagen_producto, estado) VALUES (%s,%s,%s,%s,%s,%s,'default_product.png',1)",
                            (p["codigo"], p["nombre"][:200], p["descripcion"], p["precio"], p["categoria"], p["marca"]))
            for i in range(2):
                self.ejecutar_t("INSERT INTO stock (producto_codigo, sucursal_id, stock, stock_minimo, ubicacion_stock) VALUES (%s,%s,%s,%s,%s)",
                                (p["codigo"], i + 1, p["inicial"][i], 2 if p["categoria"] != "Lubricantes" else 6,
                                 f"{'Rack' if p['categoria'] == 'Cauchos' else 'Estante'} {self.r.choice('ABCDE')}-{self.r.randint(1, 12)}"))
        for s in self.servicios:
            self.ejecutar_t("INSERT INTO servicios (id_servicio, nombre_servicio, descripcion_servicio, precio_servicio, duracion_estimada, estado, permite_filtros, tipo_servicio) VALUES (%s,%s,%s,%s,%s,1,%s,'general')",
                            (s["id"], s["nombre"], s["descripcion"], s["precio"], s["duracion"], s["filtros"]))
            for suc in (1, 2):
                if suc == 1 or not s["nombre"].lower().startswith("alineacion camion"):
                    self.ejecutar_t("INSERT INTO servicio_sucursal (servicio_id, sucursal_id, estado) VALUES (%s,%s,1)", (s["id"], suc))
        for i, (nombre, credito, moneda, datos) in enumerate(METODOS_PAGO, start=1):
            self.ejecutar_t("INSERT INTO metodos_pago (id_metodo_pago, nombre_metodo_pago, permite_credito, estado, moneda, datos_metodo_pago) VALUES (%s,%s,%s,1,%s,%s)",
                            (i, nombre, credito, moneda, datos))
        for prefijo, cedula, nombre, apellido, tel, esp in MECANICOS:
            self.ejecutar_t("INSERT INTO mecanicos (cedula_mecanico, cedula_prefijo, nombre_mecanico, apellido_mecanico, telefono_mecanico, especialidad_mecanico, foto_perfil_mecanico, estado) VALUES (%s,%s,%s,%s,%s,%s,'default.png',1)",
                            (cedula, prefijo, nombre, apellido, tel, esp))
        self.bitacora(1, "LOGIN", "AUTH", "Inicio de sesion: admin@transalca.com")
        self.bitacora(1, "CREAR", "SUCURSALES", "Configuracion inicial de sucursales, catalogo e inventario")

    def consultar_m(self, sql, datos=()):
        with self.m.cursor() as c:
            c.execute(sql, datos)
            return c.fetchall()

    def consultar_t(self, sql, datos=()):
        with self.t.cursor() as c:
            c.execute(sql, datos)
            return c.fetchall()

    def insertar_tasa(self, dia, tasa):
        self.actor(1)
        self.ejecutar_t("INSERT INTO tasas_cambio (id_tasa_cambio, fecha_tasa_cambio, tipo_tasa_cambio, monto, fuente) VALUES (%s,%s,'bcv',%s,'BCV automatico')", (tasa["id_bcv"], dia, tasa["bcv"]))
        self.ejecutar_t("INSERT INTO tasas_cambio (id_tasa_cambio, fecha_tasa_cambio, tipo_tasa_cambio, monto, fuente) VALUES (%s,%s,'usdt',%s,'Binance P2P automatico')", (tasa["id_usdt"], dia, tasa["usdt"]))

    def insertar_usuario_personal(self, u):
        self.actor(1)
        self.bitacora(1, "LOGIN", "AUTH", "Inicio de sesion: admin@transalca.com")
        self.ejecutar_m("INSERT INTO usuarios (id, nombre, apellido, cedula, cedula_prefijo, email, telefono, direccion, password_hash, tipo, foto_perfil, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'empleado','default.png',1)",
                        (u["id"], u["nombre"], u["apellido"], u["cedula"], u["cedula"][0], u["email"], u["telefono"], "Barquisimeto, Lara", generate_password_hash(u["clave"])))
        self.ejecutar_m("INSERT INTO usuario_rol (usuario_id, rol_id) VALUES (%s,%s)", (u["id"], u["rol"]))

    def insertar_cliente(self, c):
        if c["en_linea"]:
            self.actor(c["usuario_id"], c["ip"])
            self.ejecutar_m("INSERT INTO usuarios (id, nombre, apellido, cedula, cedula_prefijo, email, telefono, direccion, password_hash, tipo, foto_perfil, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'cliente','default.png',1)",
                            (c["usuario_id"], c["nombre"], c["apellido"], c["cedula"], c["cedula"][0], c["email"], c["telefono"], c["direccion"], self.hash_clientes()))
            self.ejecutar_m("INSERT INTO usuario_rol (usuario_id, rol_id) VALUES (%s,3)", (c["usuario_id"],))
        else:
            self.actor(self.r.choice([3, 3, 4]))
        id_cliente = self.ejecutar_t("INSERT INTO cliente (nombre_cliente, apellido_cliente, correo_cliente, identificador_cliente, telefono_cliente, direccion_cliente, tipo_cliente, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,1)",
                                     (c["nombre"], c["apellido"], c["email"], c["cedula"], c["telefono"], c["direccion"], c["tipo"]))
        c["id"] = id_cliente
        if c["tipo"] == "natural":
            self.ejecutar_t("INSERT INTO cliente_natural (id_cliente, usuario_id, origen_registro) VALUES (%s,%s,%s)",
                            (id_cliente, c["usuario_id"], "cliente" if c["en_linea"] else "admin"))
        else:
            self.ejecutar_t("INSERT INTO cliente_juridico (id_cliente, sector, limite_credito, dias_credito) VALUES (%s,%s,%s,%s)",
                            (id_cliente, c["sector"], c["limite"], c["dias"]))
            c["representantes"] = []
            for n in range(self.r.choice([1, 1, 2])):
                mujer = self.r.random() < 0.4
                nombre = self.r.choice(NOMBRES_M if mujer else NOMBRES_H)
                apellido = self.r.choice(APELLIDOS)
                ced = self.cedula("V", 7000000, 26000000)
                rid = self.ejecutar_t("INSERT INTO representante (empresa_rif, representante_cedula, nombre_representante, apellido_representante, telefono_representante, email_representante, cargo, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,1)",
                                      (c["cedula"], ced, nombre, apellido, self.telefono(), self.correo(nombre, apellido, 1980), CARGOS[0] if n == 0 else CARGOS[1]))
                c["representantes"].append(rid)

    def hash_clientes(self):
        if not hasattr(self, "_hash_clientes"):
            self._hash_clientes = generate_password_hash(self.args.clave_clientes)
        return self._hash_clientes

    def insertar_vehiculo(self, v):
        c = v["cliente"]
        self.actor(c["usuario_id"] if c["en_linea"] and self.r.random() < 0.6 else self.r.choice([3, 4]), c["ip"])
        aceites = {"15W40": "15W40 mineral, 4 litros", "20W50": "20W50 mineral, 4 litros", "5W30": "5W30 sintetico, 5 litros", "10W30": "10W30 semisintetico, 4 litros"}
        observacion = self.r.choice(["", "", "", "Cliente prefiere cita en la manana", "Rin de lujo, montar con cuidado", "Usa el vehiculo para trabajo diario", "Revisar tren delantero en el proximo servicio", "Tiene sensor de presion en los cauchos"])
        if v["carga"]:
            observacion = self.r.choice(["Unidad de flota", "Unidad de reparto", "Asignada a ruta Barquisimeto - Valencia", "Unidad de servicio"])
        cauchos = []
        for i in range(4 if not v["carga"] else 6):
            cauchos.append({"id": i + 1, "marca_caucho": self.r.choice(["Powertrac", "Hilo", "Wideway", "Firestone", "Rapid", "Original de fabrica"]),
                            "medida": v["medida"], "fecha_instalacion": None, "km_instalacion": max(0, v["km"] - self.r.randint(5000, 40000)),
                            "vida_util_estimada_km": 60000 if not v["carga"] else 90000, "proximo_aviso_km": 0, "observaciones": ""})
        for caucho in cauchos:
            caucho["proximo_aviso_km"] = caucho["km_instalacion"] + caucho["vida_util_estimada_km"] - 5000
        self.ejecutar_t("INSERT INTO vehiculos (marca_vehiculo, modelo_vehiculo, anio_vehiculo, placa_vehiculo, color_vehiculo, tipo_vehiculo, tipo_combustible, kilometraje_actual, aceite_info, filtros_info, refrigerante_info, observaciones_vehiculo, cauchos_vehiculo, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1)",
                        (v["marca"], v["modelo"], v["anio"], v["placa"], v["color"], v["tipo"], v["combustible"], v["km"],
                         aceites.get(v["aceite"], v["aceite"]), "Filtro de aceite y filtro de aire", "Refrigerante verde 50/50",
                         observacion, json.dumps(cauchos, ensure_ascii=False)))
        self.ejecutar_t("INSERT INTO cliente_vehiculo (cliente_cedula, vehiculo_placa, estado) VALUES (%s,%s,1)", (c["cedula"], v["placa"]))
        if c["tipo"] == "juridica" and c.get("representantes"):
            self.ejecutar_t("INSERT INTO empresa_vehiculo_representante (empresa_representante_id, vehiculo_placa, tipo_operacion) VALUES (%s,%s,%s)",
                            (self.r.choice(c["representantes"]), v["placa"], self.r.choice(["asignacion", "registro"])))

    def insertar_orden(self, o):
        c = o["cliente"]
        if o["en_linea"]:
            self.actor(c["usuario_id"], c["ip"])
            if self.r.random() < 0.7:
                self.bitacora(c["usuario_id"], "LOGIN", "AUTH", f"Inicio de sesion: {c['email']}", c["ip"])
        else:
            self.actor(self.r.choice([3, 3, 3, 4]))
        orden_id = self.ejecutar_t("INSERT INTO ordenes_venta (id_orden_venta, cliente_cedula, sucursal_id, total_orden_venta, estado, metodo_pago_id, tasa_cambio_id, tipo_pago) VALUES (%s,%s,%s,%s,'pendiente',%s,%s,%s)",
                                   (o["id"], c["cedula"], o["sucursal"], o["total"], o["metodo"], o["tasa_id"], o["tipo_pago"]))
        for producto, cantidad, precio in o["detalle_p"]:
            self.ejecutar_t("INSERT INTO detalle_orden_venta_productos (orden_id, producto_codigo, cantidad_detalle_orden_venta_producto, precio_unitario_producto) VALUES (%s,%s,%s,%s)",
                            (orden_id, producto["codigo"], cantidad, precio))
        for servicio, cantidad, precio in o["detalle_s"]:
            self.ejecutar_t("INSERT INTO detalle_orden_venta_servicios (orden_id, servicio_id, cantidad_detalle_orden_venta_servicio, precio_unitario_servicio) VALUES (%s,%s,%s,%s)",
                            (orden_id, servicio["id"], cantidad, precio))
        if o["tipo_pago"] == "credito":
            vence = o["dia"] + timedelta(days=c["dias"])
            o["credito_id"] = self.ejecutar_t("INSERT INTO creditos_orden_venta (orden_venta_id, fecha_inicio_credito, fecha_vencimiento_credito, estado_credito) VALUES (%s,%s,%s,'pendiente')",
                                              (orden_id, o["dia"], vence))
        if o["metodo"] in (1, 2, 5, 6):
            nombre = f"comp_{c['cedula']}_{int(o['instante'].timestamp() * 1000)}_comprobante.png"
            o["comprobante"] = nombre
            o["comprobante_id"] = self.ejecutar_t("INSERT INTO comprobantes_pago (orden_venta_id, imagen_url, estado) VALUES (%s,%s,'pendiente')", (orden_id, nombre))
            self.ejecutar_t("INSERT INTO solicitudes_validacion (tipo, comprobante_pago_id, estado_validacion) VALUES ('factura',%s,'pendiente')", (o["comprobante_id"],))
            if o["en_linea"]:
                self.notificar_staff("pago", "Nuevo comprobante por validar", f"El cliente {c['nombre']} subio el comprobante de la orden #{orden_id}.", "media", f"/admin/payments", orden_id)

    def resolver_orden(self, o):
        c = o["cliente"]
        revisor = self.r.choice([3, 3, 4, 1])
        self.actor(revisor)
        estado = o["estado"]
        if o.get("comprobante_id"):
            observacion = None
            if estado == "aprobada":
                estado_comp = "verificado"
            elif estado == "rechazada":
                estado_comp = "rechazado"
                observacion = self.r.choice(["La referencia no coincide con el estado de cuenta", "El monto transferido es menor al total de la orden", "Comprobante ilegible, por favor subir otra imagen"])
            else:
                estado_comp = "rechazado"
                observacion = "Orden cancelada a solicitud del cliente"
            self.ejecutar_t("UPDATE comprobantes_pago SET estado=%s, observaciones=%s WHERE id_comprobante_pago=%s", (estado_comp, observacion, o["comprobante_id"]))
            self.ejecutar_t("UPDATE solicitudes_validacion SET estado_validacion=%s, alerta_vista=1 WHERE comprobante_pago_id=%s",
                            ("aprobada" if estado == "aprobada" else "rechazada", o["comprobante_id"]))
        self.ejecutar_t("UPDATE ordenes_venta SET estado=%s WHERE id_orden_venta=%s", (estado, o["id"]))
        if o["tipo_pago"] == "credito":
            self.ejecutar_t("UPDATE creditos_orden_venta SET estado_credito=%s WHERE id_credito=%s", ("activo" if estado == "aprobada" else "anulado", o["credito_id"]))
        if estado == "aprobada":
            self.notificar_cliente(c, "pago", "Pago aprobado", f"Tu orden #{o['id']} fue aprobada. Gracias por tu compra.", "media", "/client/orders", o["id"])
            self.revisar_stock(o)
        elif estado == "rechazada":
            self.notificar_cliente(c, "pago", "Pago rechazado", f"El pago de la orden #{o['id']} no pudo ser verificado. Revisa el detalle en tu historial.", "alta", "/client/orders", o["id"])

    def revisar_stock(self, o):
        for producto, _, _ in o["detalle_p"]:
            fila = self.consultar_t("SELECT stock, stock_minimo FROM stock WHERE producto_codigo=%s AND sucursal_id=%s", (producto["codigo"], o["sucursal"]))
            if fila and fila[0]["stock"] <= fila[0]["stock_minimo"] and self.r.random() < 0.5:
                sucursal = SUCURSALES[o["sucursal"] - 1][1]
                self.notificar_staff("sistema", f"Stock bajo: {producto['nombre']}", f"El producto {producto['nombre']} ({producto['codigo']}) tiene stock bajo en {sucursal}: {fila[0]['stock']} u", "alta", "/admin/inventory", None)

    def notificar_cliente(self, c, tipo, titulo, mensaje, prioridad, enlace, referencia):
        if not c.get("en_linea") and c["tipo"] != "juridica":
            return
        leida = 1 if (FIN - self.ahora).days > 6 or self.r.random() < 0.4 else 0
        self.ejecutar_t("INSERT INTO notificaciones (usuario_id, cliente_cedula, tipo_notificacion, titulo_notificacion, mensaje_notificacion, prioridad_notificacion, leida, enlace, referencia) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                        (c.get("usuario_id"), c["cedula"], tipo, titulo, mensaje, prioridad, leida, enlace, referencia))

    def notificar_staff(self, tipo, titulo, mensaje, prioridad, enlace, referencia):
        for uid in (1, 4):
            leida = 1 if (FIN - self.ahora).days > 3 or self.r.random() < 0.3 else 0
            self.ejecutar_t("INSERT INTO notificaciones (usuario_id, cliente_cedula, tipo_notificacion, titulo_notificacion, mensaje_notificacion, prioridad_notificacion, leida, enlace, referencia) VALUES (%s,NULL,%s,%s,%s,%s,%s,%s,%s)",
                            (uid, tipo, titulo, mensaje, prioridad, leida, enlace, referencia))

    def insertar_pago_credito(self, credito, monto, nota):
        self.actor(self.r.choice([1, 4]))
        self.ejecutar_t("INSERT INTO pagos_credito (id_credito, monto_pago, observaciones_pago) VALUES (%s,%s,%s)", (credito["orden"]["credito_id"], monto, nota))
        if nota == "Pago total del credito":
            self.ejecutar_t("UPDATE creditos_orden_venta SET estado_credito='pagado', fecha_pago_credito=%s WHERE id_credito=%s", (self.ahora, credito["orden"]["credito_id"]))

    def insertar_trabajo(self, t):
        self.actor(self.r.choice([3, 4]))
        estado_inicial = "pendiente" if t["estado"] == "pendiente" else "asignado"
        sid = self.ejecutar_t("INSERT INTO servicio_mecanico (servicio_id, mecanico_cedula, orden_venta_id, estado_servicio, observaciones_servicio, cliente_cedula, vehiculo_placa) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                              (t["servicio"]["id"], t["mecanico"], t["orden"]["id"], estado_inicial,
                               self.r.choice(["", "Cliente espera en sala", "Dejo el vehiculo en la manana", "Revisar presion de cauchos al final", ""]),
                               t["orden"]["cliente"]["cedula"], t["vehiculo"]["placa"]))
        t["sid"] = sid
        if t["estado"] in ("en_proceso", "completado", "cancelado"):
            self.reloj(self.ahora + timedelta(minutes=self.r.randint(10, 40)), 4)
            self.ejecutar_t("UPDATE servicio_mecanico SET estado_servicio='en_proceso' WHERE id_servicio_mecanico=%s", (sid,))
        if t["estado"] in ("completado", "cancelado"):
            self.reloj(self.ahora + timedelta(minutes=self.r.randint(25, 120)), 4)
            self.ejecutar_t("UPDATE servicio_mecanico SET estado_servicio=%s WHERE id_servicio_mecanico=%s", (t["estado"], sid))
        if t["estado"] == "completado":
            porcentaje = self.r.choice([10, 12, 15, 15, 20, 25])
            self.ejecutar_t("INSERT INTO comisiones_mecanico (servicio_mecanico_id, precio_servicio_comision, porcentaje_comision) VALUES (%s,%s,%s)",
                            (sid, dinero(t["precio"] if t["orden"]["moneda"] == "usd" else t["precio"] / self.tasas[t["orden"]["dia"]]["bcv"]), porcentaje))
            self.registrar_bitacora_vehiculo(t)

    def registrar_bitacora_vehiculo(self, t):
        v = t["vehiculo"]
        v["km"] += self.r.randint(800, 6000)
        aceite = next((p for p, _, _ in t["orden"]["detalle_p"] if p["categoria"] == "Lubricantes"), None)
        cauchos = [f"{p['nombre']} x{n}" for p, n, _ in t["orden"]["detalle_p"] if p["categoria"] == "Cauchos"]
        productos = [f"{p['nombre']} x{n}" for p, n, _ in t["orden"]["detalle_p"]]
        cambio = "aceite" in t["servicio"]["nombre"].lower()
        proximo = f"Proximo cambio de aceite a los {v['km'] + 5000} km o en 6 meses" if cambio else self.r.choice(["Revision de cauchos en 3 meses", f"Rotacion a los {v['km'] + 10000} km", "Alineacion en 6 meses", "Sin observaciones"])
        self.ejecutar_t("UPDATE vehiculos SET kilometraje_actual=%s WHERE placa_vehiculo=%s", (v["km"], v["placa"]))
        self.ejecutar_t("INSERT INTO bitacora_vehiculo (descripcion_bitacora, kilometraje, aceite_usado, filtros_usados, refrigerante_usado, productos_usados, cauchos_usados, proximo_mantenimiento, observaciones_bitacora, vehiculo_placa, servicio_mecanico_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                        (f"Servicio realizado: {t['servicio']['nombre']}", v["km"], aceite["nombre"] if aceite and cambio else None,
                         "Filtro de aceite" if cambio else None, None, "; ".join(productos), "; ".join(cauchos), proximo,
                         self.r.choice(["Trabajo realizado sin novedad", "Se recomienda revisar pastillas de freno", "Cauchos traseros con desgaste irregular", "Se ajusto presion a 32 psi", "Cliente conforme con el servicio", None]),
                         v["placa"], t["sid"]))
        if cambio or cauchos:
            self.notificar_cliente(t["orden"]["cliente"], "mantenimiento", "Mantenimiento registrado", f"Se registro el servicio de {t['servicio']['nombre'].lower()} para tu vehiculo {v['placa']}.", "baja", "/client/vehicles", None)

    def insertar_compra(self, compra):
        self.actor(self.r.choice([1, 4]))
        total = sum(Decimal(costo) * n for _, n, costo in compra["lineas"])
        proveedor = compra["proveedor"]
        cid = self.ejecutar_t("INSERT INTO ordenes_compra (proveedor_rif, sucursal_id, total_orden_compra, estado, observaciones_orden_compra) VALUES (%s,%s,%s,'pendiente',%s)",
                              (proveedor[1], compra["sucursal"], dinero(total), self.r.choice(["Reposicion de inventario", "Pedido quincenal", "Entrega en la sucursal", ""])))
        for p, n, costo in compra["lineas"]:
            self.ejecutar_t("INSERT INTO detalle_orden_compra (orden_compra_id, producto_codigo, cantidad, precio_unitario_compra, subtotal) VALUES (%s,%s,%s,%s,%s)",
                            (cid, p["codigo"], n, costo, dinero(Decimal(costo) * n)))
        if compra["estado"] == "comprado":
            self.reloj(self.ahora + timedelta(hours=self.r.randint(20, 70)), 4)
            for p, n, _ in compra["lineas"]:
                self.ejecutar_t("UPDATE stock SET stock = stock + %s WHERE producto_codigo=%s AND sucursal_id=%s", (n, p["codigo"], compra["sucursal"]))
            self.ejecutar_t("UPDATE ordenes_compra SET estado='comprado' WHERE id_orden_compra=%s", (cid,))

    def insertar_promocion(self, p):
        self.actor(1)
        self.ejecutar_t("INSERT INTO promociones (id_promocion, nombre_promocion, descripcion_promocion, tipo_promocion, puntos_requeridos, recompensa_promocion, imagen_tarjeta, estado, fecha_inicio_promocion, fecha_fin_promocion) VALUES (%s,%s,%s,%s,%s,%s,NULL,%s,%s,%s)",
                        (p["id"], p["nombre"], p["descripcion"], p["tipo"], p["puntos"], p["recompensa"], p["estado"], p["inicio"], p["fin"]))

    def insertar_tarjeta(self, tarjeta):
        self.actor(3)
        tid = self.ejecutar_t("INSERT INTO tarjeta_fidelidad (cliente_cedula, promocion_id, puntos_acumulados, canjeada) VALUES (%s,1,0,0)", (tarjeta["cedula"],))
        puntos = 0
        for i, o in enumerate(tarjeta["ordenes"]):
            momento = o["instante"] + timedelta(minutes=80)
            if momento > FIN:
                break
            self.reloj(max(momento, self.ahora), 3)
            if puntos >= 5:
                self.ejecutar_t("INSERT INTO historial_puntos (tarjeta_id, puntos, tipo_historial_punto, descripcion_historial_punto) VALUES (%s,%s,'canje','Canje de cambio de aceite gratis')", (tid, -5))
                puntos -= 5
                continue
            puntos += 1
            self.ejecutar_t("INSERT INTO historial_puntos (tarjeta_id, puntos, tipo_historial_punto, descripcion_historial_punto) VALUES (%s,1,'suma','Punto acumulado via escaneo QR')", (tid,))
        self.ejecutar_t("UPDATE tarjeta_fidelidad SET puntos_acumulados=%s WHERE id_tarjeta_fidelidad=%s", (puntos, tid))

    def insertar_qr(self, q):
        self.actor(1)
        payload = {"kind": q["utilidad"], "utilidad": q["utilidad"], "referencia_id": q["ref"], "estado": "activa",
                   "assigned_at": self.ahora.isoformat(timespec="seconds"), "ttl_minutos": 525600,
                   "expires_at": (self.ahora + timedelta(days=365)).isoformat(timespec="seconds"), "fulfilled_at": None, "nota": q["nota"]}
        self.ejecutar_t("INSERT INTO qr_codes (usuario_cedula, tipo_qr_code, contenido, utilidad, referencia_qr_code, promocion_id, servicio_id, estado) VALUES (%s,%s,%s,%s,%s,%s,%s,1)",
                        (self.cedula_admin, q["tipo"], json.dumps(payload, ensure_ascii=False), q["utilidad"], q["ref"],
                         q["ref"] if q["utilidad"] == "promocion" else None, q["ref"] if q["utilidad"] == "servicio" else None))

    def insertar_ticket(self, t):
        c = t["cliente"]
        self.actor(c.get("usuario_id") or 3, c["ip"])
        tid = self.ejecutar_t("INSERT INTO tickets_soporte (cliente_cedula, asunto, descripcion_ticket_soporte, estado, prioridad_ticket, referencia_tipo, referencia_id) VALUES (%s,%s,%s,'abierto',%s,%s,%s)",
                              (c["cedula"], t["asunto"], t["texto"], t["prioridad"], t["ref"], t["ref_id"]))
        if t["estado"] == "abierto":
            return
        respuestas = [
            (4, "admin", self.r.choice(["Buen dia, gracias por escribirnos. Ya estamos revisando su caso.", "Hola, recibimos su solicitud y la estamos atendiendo.", "Saludos, en breve le damos respuesta."])),
            (c.get("usuario_id") or 0, "cliente", self.r.choice(["Gracias, quedo atento.", "Perfecto, espero su respuesta.", "Ok, muchas gracias por la pronta respuesta."])),
            (self.r.choice([1, 4]), "admin", self.r.choice(["Listo, su caso fue resuelto. Cualquier otra duda estamos a la orden.", "Le confirmamos que ya se realizo el ajuste solicitado.", "Puede pasar por la sucursal principal y con gusto lo atendemos."])),
        ]
        estados = {"en_revision": 1, "espera_cliente": 1, "resuelto": 3, "cerrado": 3}
        for autor, tipo_autor, mensaje in respuestas[: estados[t["estado"]]]:
            self.reloj(self.ahora + timedelta(minutes=self.r.randint(20, 600)), autor if tipo_autor == "admin" else (c.get("usuario_id") or 1))
            if self.ahora > FIN:
                self.reloj(FIN - timedelta(minutes=5))
            self.ejecutar_t("INSERT INTO ticket_respuestas (ticket_id, autor_id, autor_tipo, mensaje_ticket_respuesta) VALUES (%s,%s,%s,%s)", (tid, autor, tipo_autor, mensaje))
        self.ejecutar_t("UPDATE tickets_soporte SET estado=%s WHERE id_ticket_soporte=%s", (t["estado"], tid))
        self.notificar_cliente(c, "ticket", "Respuesta a tu ticket", f"Tu ticket #{tid} tiene una nueva respuesta.", "baja", "/client/help", tid)

    def insertar_carrito(self, c, producto, cantidad):
        self.actor(c["usuario_id"], c["ip"])
        self.ejecutar_t("INSERT INTO carrito_compra (cliente_cedula, producto_codigo, tipo_carrito, cantidad_carrito) VALUES (%s,%s,0,%s)", (c["cedula"], producto["codigo"], cantidad))

    def insertar_ingreso(self, uid, ip):
        usuario = next((u for u in self.usuarios if u["id"] == uid), None)
        email = usuario["email"] if usuario else "admin@transalca.com"
        self.bitacora(uid, "LOGIN", "AUTH", f"Inicio de sesion: {email}", ip or f"10.0.0.{10 + uid}")

    def cerrar(self):
        self.actor(1)
        for credito in self.creditos:
            if credito["estado"] == "vencido":
                self.ejecutar_t("UPDATE creditos_orden_venta SET estado_credito='vencido', notificacion_7d=1, notificacion_2d=1, notificacion_vencido=1 WHERE id_credito=%s", (credito["orden"]["credito_id"],))
                self.notificar_cliente(credito["orden"]["cliente"], "credito", "Credito vencido", f"El credito de la orden #{credito['orden']['id']} vencio el {credito['vence'].strftime('%d/%m/%Y')}.", "alta", "/client/orders", credito["orden"]["id"])
            elif credito["estado"] == "activo":
                dias = (credito["vence"] - FIN.date()).days
                self.ejecutar_t("UPDATE creditos_orden_venta SET notificacion_7d=%s, notificacion_2d=%s WHERE id_credito=%s", (int(dias <= 7), int(dias <= 2), credito["orden"]["credito_id"]))
        self.generar_predicciones()
        stock = self.consultar_t("SELECT producto_codigo, sucursal_id, stock FROM stock")
        diferencias = [s for s in stock if s["stock"] != self.por_codigo[s["producto_codigo"]]["existencias"][s["sucursal_id"] - 1]]
        negativos = [s for s in stock if s["stock"] < 0]
        print(f"stock distinto al Excel: {len(diferencias)} | negativos: {len(negativos)}")
        self.aplicar_sucursales()

    def aplicar_sucursales(self):
        self.actor(1)
        for sentencia in SQL_SUCURSALES.read_text(encoding="utf-8").split(";"):
            if sentencia.strip() and not sentencia.strip().upper().startswith("SET @"):
                self.ejecutar_t(sentencia, None)
        print("sucursales: " + ", ".join(s["nombre_sucursal"] for s in self.consultar_t("SELECT nombre_sucursal FROM sucursales ORDER BY id_sucursal")))

    def generar_predicciones(self):
        import os
        os.environ["DB_TRANSALCA_NAME"] = self.args.transalca
        os.environ["DB_MANTENIMIENTO_NAME"] = self.args.mantenimiento
        from config import config
        config.DB_CONFIG_TRANSALCA.update(host=self.args.host, port=self.args.puerto, user=self.args.usuario, password=self.args.clave, database=self.args.transalca)
        config.DB_CONFIG_MANTENIMIENTO.update(host=self.args.host, port=self.args.puerto, user=self.args.usuario, password=self.args.clave, database=self.args.mantenimiento)
        from model.vehicle_log_model import VehicleLogModel
        modelo = VehicleLogModel()
        modelo.con_transalca()
        with modelo.con_transalca().cursor() as c:
            c.execute("SET TIMESTAMP = %s", (FIN.timestamp(),))
        total = modelo._generate_predictions()
        with modelo.con_transalca().cursor() as c:
            c.execute("UPDATE bitacora_prediccion SET estado='atendida' WHERE fecha_estimada < %s AND RAND() < 0.4", (FIN.date(),))
        print(f"predicciones: {total}")


def argumentos():
    p = argparse.ArgumentParser()
    p.add_argument("--excel", required=True)
    p.add_argument("--transalca", default="db_transalca_pruebas")
    p.add_argument("--mantenimiento", default="db_mantenimiento_pruebas")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=3306)
    p.add_argument("--usuario", default="root")
    p.add_argument("--clave", default="")
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--clave-superusuario", dest="clave_superusuario", required=True)
    p.add_argument("--clave-vendedor", dest="clave_vendedor", required=True)
    p.add_argument("--clave-encargado", dest="clave_encargado", required=True)
    p.add_argument("--clave-clientes", dest="clave_clientes", required=True)
    return p.parse_args()


if __name__ == "__main__":
    Generador(argumentos()).ejecutar()

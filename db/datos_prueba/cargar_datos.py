import argparse
import re
import subprocess
import sys
from pathlib import Path

import pymysql

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "test"))

from helpers.schema_loader import rewrite_database_names, split_statements

ARCHIVOS = {"transalca": CARPETA / "db_transalca_datos.sql", "mantenimiento": CARPETA / "db_mantenimiento_datos.sql"}
GENERICOS = {"transalca": "db_transalca", "mantenimiento": "db_mantenimiento"}
DEFINER_RE = re.compile(r"/\*!50017 DEFINER=`[^`]*`@`[^`]*`\s*\*/\s*|DEFINER=`[^`]*`@`[^`]*`\s*")


def conectar(args, base=None):
    return pymysql.connect(host=args.host, port=args.puerto, user=args.usuario, password=args.clave, database=base,
                           charset="utf8mb4", autocommit=True, cursorclass=pymysql.cursors.DictCursor)


def exportar(args):
    origen = {"transalca": args.transalca, "mantenimiento": args.mantenimiento}
    inverso = {origen["transalca"]: GENERICOS["transalca"], origen["mantenimiento"]: GENERICOS["mantenimiento"]}
    for clave, base in origen.items():
        comando = [args.mysqldump, f"--host={args.host}", f"--port={args.puerto}", f"--user={args.usuario}",
                   "--routines", "--triggers", "--single-transaction", "--skip-comments", "--skip-dump-date",
                   "--default-character-set=utf8mb4", "--extended-insert", "--net-buffer-length=60000", base]
        if args.clave:
            comando.insert(4, f"--password={args.clave}")
        sql = subprocess.run(comando, capture_output=True, check=True).stdout.decode("utf-8")
        sql = DEFINER_RE.sub("", sql)
        sql = rewrite_database_names(sql, inverso)
        sql = "\n".join(linea for linea in sql.splitlines() if not linea.startswith("--")) + "\n"
        ARCHIVOS[clave].write_text(sql, encoding="utf-8", newline="\n")
        print("exportado", ARCHIVOS[clave].name, len(sql) // 1024, "KB")


def cargar(args):
    if not args.confirmar:
        raise SystemExit("La carga borra todas las tablas de las bases destino. Repita con --confirmar.")
    destino = {"transalca": args.transalca, "mantenimiento": args.mantenimiento}
    mapa = {GENERICOS["transalca"]: destino["transalca"], GENERICOS["mantenimiento"]: destino["mantenimiento"]}
    if args.crear:
        servidor = conectar(args)
        with servidor.cursor() as c:
            for base in destino.values():
                c.execute(f"CREATE DATABASE IF NOT EXISTS `{base}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        servidor.close()
    for clave in ("mantenimiento", "transalca"):
        base = destino[clave]
        sql = rewrite_database_names(ARCHIVOS[clave].read_text(encoding="utf-8"), mapa)
        con = conectar(args, base)
        with con.cursor() as c:
            c.execute("SET FOREIGN_KEY_CHECKS=0")
            c.execute("SELECT TABLE_NAME, TABLE_TYPE FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s", (base,))
            for fila in c.fetchall():
                tipo = "VIEW" if fila["TABLE_TYPE"] == "VIEW" else "TABLE"
                c.execute(f"DROP {tipo} IF EXISTS `{fila['TABLE_NAME']}`")
            c.execute("SELECT ROUTINE_NAME, ROUTINE_TYPE FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=%s", (base,))
            for fila in c.fetchall():
                c.execute(f"DROP {fila['ROUTINE_TYPE']} IF EXISTS `{fila['ROUTINE_NAME']}`")
            for sentencia in split_statements(sql):
                c.execute(sentencia)
            c.execute("SET FOREIGN_KEY_CHECKS=1")
        con.close()
        print("cargada", base)
    if args.comprobantes:
        comprobantes(args, Path(args.comprobantes))


def comprobantes(args, carpeta):
    from PIL import Image, ImageDraw, ImageFont
    carpeta.mkdir(parents=True, exist_ok=True)
    con = conectar(args, args.transalca)
    with con.cursor() as c:
        c.execute(
            "SELECT cp.imagen_url, cp.fecha_comprobante, o.total_orden_venta, o.id_orden_venta, m.nombre_metodo_pago, m.moneda, "
            "c.nombre_cliente, c.apellido_cliente FROM comprobantes_pago cp "
            "JOIN ordenes_venta o ON o.id_orden_venta = cp.orden_venta_id "
            "JOIN metodos_pago m ON m.id_metodo_pago = o.metodo_pago_id "
            "JOIN cliente c ON c.identificador_cliente = o.cliente_cedula")
        filas = c.fetchall()
    con.close()
    try:
        titulo = ImageFont.load_default(size=26)
        texto = ImageFont.load_default(size=18)
    except TypeError:
        titulo = texto = ImageFont.load_default()
    creados = 0
    for fila in filas:
        ruta = carpeta / Path(fila["imagen_url"]).name
        if ruta.exists():
            continue
        imagen = Image.new("RGB", (480, 640), "white")
        dibujo = ImageDraw.Draw(imagen)
        dibujo.rectangle((0, 0, 480, 90), fill=(16, 82, 150) if fila["moneda"] == "bs" else (36, 122, 82))
        dibujo.text((24, 30), fila["nombre_metodo_pago"].upper(), font=titulo, fill="white")
        referencia = str(abs(hash(fila["imagen_url"])) % 10 ** 10).zfill(10)
        monto = f"Bs. {fila['total_orden_venta']:,.2f}" if fila["moneda"] == "bs" else f"$ {fila['total_orden_venta']:,.2f}"
        lineas = [
            ("Operacion exitosa", titulo),
            (f"Fecha: {fila['fecha_comprobante']:%d/%m/%Y %I:%M %p}", texto),
            (f"Referencia: {referencia}", texto),
            (f"Monto: {monto}", titulo),
            ("Beneficiario: Transalca Group C.A.", texto),
            (f"Ordenante: {fila['nombre_cliente']} {fila['apellido_cliente'] or ''}".strip(), texto),
            (f"Concepto: Orden #{fila['id_orden_venta']}", texto),
        ]
        y = 130
        for contenido, fuente in lineas:
            dibujo.text((32, y), contenido, font=fuente, fill=(30, 30, 30))
            y += 62
        imagen.save(ruta, "PNG", optimize=True)
        creados += 1
    print("comprobantes creados:", creados, "de", len(filas))


def argumentos():
    p = argparse.ArgumentParser()
    p.add_argument("accion", choices=("exportar", "cargar", "comprobantes"))
    p.add_argument("--transalca", required=True)
    p.add_argument("--mantenimiento", required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=3306)
    p.add_argument("--usuario", default="root")
    p.add_argument("--clave", default="")
    p.add_argument("--mysqldump", default="mysqldump")
    p.add_argument("--comprobantes", default=str(RAIZ / "public" / "assets" / "comprobantes"))
    p.add_argument("--crear", action="store_true")
    p.add_argument("--confirmar", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    a = argumentos()
    if a.accion == "exportar":
        exportar(a)
    elif a.accion == "cargar":
        cargar(a)
    else:
        comprobantes(a, Path(a.comprobantes))

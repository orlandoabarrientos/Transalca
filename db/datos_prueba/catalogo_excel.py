import re
from decimal import Decimal, InvalidOperation

import openpyxl

MARCAS_COMPUESTAS = (
    "ROYAL BLACK", "ATLANTIC OIL", "FC FAUCI", "MAXI TIRE", "DOUBLE COIN", "GOOD YEAR", "GOOD TYRE",
    "GT RADIAL", "BF GOODRICH", "SUPER CAMEL", "TRIANGLE TIRE", "DOUBLE STAR", "FORTUNE TIRE",
)
CORRECCION_MARCAS = {
    "DURACEL": "DURACELL", "EXTREMA": "EXTREME", "GOODYEAR": "GOOD YEAR", "GOOD TYRE": "GOOD YEAR",
    "POWERTAC": "POWERTRAC", "NOVAMAXX": "NOVAMAX", "SHELL HELIX": "SHELL",
}
CORRECCION_PALABRAS = {"DURACEL": "DURACELL", "POWERTAC": "POWERTRAC", "NOVAMAXX": "NOVAMAX", "EXTREMA": "EXTREME"}
SIGLAS = {"ATF", "GDI", "MAX", "DX", "III", "MP", "FC", "ARO", "TDI", "VM", "AMP", "TBR", "PCR", "SAE", "LT", "AT", "HT", "MT", "XL", "N"}
MEDIDA_RE = re.compile(r"^(LT)?\d+(?:[.,]\d+)?(?:/\d+)?R\d+(?:[.,]\d+)?C?$", re.I)
VISCOSIDAD_RE = re.compile(r"(?<![A-Z0-9])(\d{1,2}W\d{2,3}|SAE ?\d{2})(?![A-Z0-9])", re.I)
EMPAQUE_RE = re.compile(r"(?<![A-Z0-9])(\d+(?:[.,]\d+)?\s*(?:L|LT|LTS|LITROS?|ML)|PAILA|GARRAFA|GALON)(?![A-Z0-9])", re.I)
PREFIJOS_LUBRICANTE = ("ACEITE", "VALVULINA", "ATF", "LIGA", "REFRIGERANTE", "GRASA", "HIDRAULICO", "LIQUIDO")
UBICACIONES = (8, 9, 10, 11)


def _precio(valor):
    if valor is None or isinstance(valor, bool):
        return None
    texto = str(valor).replace("$", "").replace(",", ".").strip()
    try:
        numero = Decimal(texto)
    except InvalidOperation:
        return None
    if not numero.is_finite() or numero <= 0 or numero > 5000:
        return None
    return numero.quantize(Decimal("0.01"))


def _entero(valor):
    try:
        numero = int(float(valor))
    except (TypeError, ValueError):
        return 0
    return max(0, min(numero, 500))


def _texto(valor):
    return re.sub(r"\s+", " ", str(valor or "")).strip()


def _sin_medida(texto):
    partes = _texto(texto).split(" ")
    while partes and MEDIDA_RE.match(partes[0]):
        partes = partes[1:]
    return " ".join(partes)


def _marca(texto):
    limpio = _sin_medida(texto).upper()
    for compuesta in MARCAS_COMPUESTAS:
        if limpio.startswith(compuesta):
            return CORRECCION_MARCAS.get(compuesta, compuesta)
    primera = limpio.split(" ")[0] if limpio else ""
    return CORRECCION_MARCAS.get(primera, primera)


def _titulo(texto):
    texto = _texto(texto).replace("´´", '"').replace("´", "'")
    palabras = []
    for palabra in texto.split(" "):
        mayuscula = CORRECCION_PALABRAS.get(palabra.upper(), palabra.upper())
        if re.search(r"\d", palabra) or mayuscula.strip("()/-") in SIGLAS:
            palabras.append(mayuscula)
        else:
            palabras.append(mayuscula.capitalize())
    return " ".join(palabras)


def _existencias(fila):
    valores = [_entero(fila[i]) if i < len(fila) else 0 for i in UBICACIONES]
    return valores[0] + valores[1], valores[2] + valores[3]


def neumaticos(hoja):
    productos = []
    seccion = ""
    for fila in hoja.iter_rows(min_row=12, values_only=True):
        medida = _texto(fila[1])
        if re.match(r"^RIN\s", medida.upper()):
            seccion = medida.upper()
            continue
        precio = _precio(fila[3])
        modelo = _sin_medida(fila[2])
        medida = medida.upper().replace("LT", "", 1) if medida.upper().startswith("LT") else medida
        if not precio or not modelo or not re.search(r"\d", medida):
            continue
        rin = re.search(r"RIN\s+([\d.]+)", seccion)
        uso = "carga pesada" if "TBR" in seccion else "vehiculos livianos y camionetas"
        marca = _marca(modelo)
        productos.append({
            "categoria": "Cauchos",
            "marca": marca,
            "nombre": f"Caucho {medida.upper()} {_titulo(modelo)}",
            "descripcion": f"Neumatico {medida.upper()} rin {rin.group(1) if rin else ''} para {uso}. Modelo {_titulo(modelo)}.",
            "precio": precio,
            "existencias": _existencias(fila),
        })
    return productos


def lubricantes(hoja):
    productos = []
    seccion = ""
    for fila in hoja.iter_rows(min_row=5, values_only=True):
        if _texto(fila[1]):
            seccion = _texto(fila[1]).upper()
        marca = _marca(fila[2])
        descripcion = _texto(fila[3])
        precio = _precio(fila[4])
        if not precio or not marca or not descripcion or marca in ("MARCA", "VISCOSIDAD"):
            continue
        nombre = _titulo(descripcion)
        if not descripcion.upper().startswith(PREFIJOS_LUBRICANTE):
            nombre = "Aceite " + nombre
        viscosidad = VISCOSIDAD_RE.search(descripcion)
        empaque = EMPAQUE_RE.search(descripcion)
        texto = descripcion.upper()
        if "VALVULINA" in texto or "TRANSMISION" in texto and "ATF" not in texto:
            tipo = "Aceite de transmision manual"
        elif "ATF" in texto or "DEXRON" in texto:
            tipo = "Aceite de transmision automatica"
        elif "HIDRAULICO" in texto:
            tipo = "Aceite hidraulico"
        elif "4T" in texto:
            tipo = "Aceite para motos 4 tiempos"
        elif "DIESEL" in texto or "DIESEL" in seccion or "SAE50" in texto.replace(" ", ""):
            tipo = "Aceite de motor diesel"
        else:
            tipo = "Aceite de motor"
        detalle = [tipo]
        if viscosidad:
            detalle.append(viscosidad.group(1).upper().replace("SAE ", "SAE"))
        if "SEMI" in texto:
            detalle.append("semisintetico")
        elif "SINTETIC" in texto:
            detalle.append("sintetico")
        elif "MINERAL" in texto:
            detalle.append("mineral")
        detalle.append(f"marca {_titulo(marca)}")
        if empaque:
            detalle.append(f"presentacion {empaque.group(1).lower()}")
        productos.append({
            "categoria": "Lubricantes",
            "marca": marca,
            "nombre": nombre,
            "descripcion": " ".join(detalle) + ".",
            "precio": precio,
            "existencias": None,
        })
    return productos


def baterias(hoja):
    productos = []
    for fila in hoja.iter_rows(min_row=4, values_only=True):
        amperaje = _texto(fila[1]).upper()
        modelo = _texto(fila[2])
        precio = _precio(fila[3])
        if not precio or not modelo or "AMP" not in amperaje:
            continue
        marca = _marca(modelo)
        productos.append({
            "categoria": "Baterias",
            "marca": marca,
            "nombre": f"Bateria {_titulo(modelo)}" + ("" if amperaje.split(" ")[0] in modelo else f" {amperaje}"),
            "descripcion": f"Bateria automotriz de {amperaje.replace('AMP', 'amperios').strip()} libre de mantenimiento.",
            "precio": precio,
            "existencias": _existencias(fila),
        })
    return productos


def servicios(hoja):
    lista = []
    vistos = set()
    for fila in hoja.iter_rows(min_row=3, max_row=39, values_only=True):
        nombre = _texto(fila[1])
        precio = _precio(fila[2])
        if not nombre or not precio or nombre.upper() in vistos:
            continue
        vistos.add(nombre.upper())
        lista.append({"nombre": _titulo(nombre)[:200], "precio": precio})
    return lista


def leer_catalogo(ruta):
    libro = openpyxl.load_workbook(ruta, data_only=True)
    productos = neumaticos(libro["NEUMATICOS "]) + lubricantes(libro["LUBRICANTES"]) + baterias(libro["BATERIAS"])
    unicos = {}
    for producto in productos:
        unicos.setdefault(producto["nombre"].upper(), producto)
    return list(unicos.values()), servicios(libro["SERVICIOS"])

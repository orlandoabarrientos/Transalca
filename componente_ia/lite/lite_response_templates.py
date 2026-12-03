import math
import re
from .lite_entities import normalize

MISSING = "No tengo esa información configurada/verificada actualmente."
UNVERIFIED_VEHICLE = "No tengo esa compatibilidad verificada actualmente. Si me indicas la medida del caucho, puedo revisar disponibilidad y precios."
UNSUPPORTED = "Solo puedo ayudarte con información de Transalca, cauchos, servicios y vehículos registrados."
GREETING = ("¡Hola! Soy el asistente de Transalca. Puedo ayudarte con cauchos, aceites y baterías: precios, disponibilidad, "
            "servicios y sus tiempos, métodos de pago, sucursales, promociones, cómo comprar en línea y consejos de mantenimiento.")
SYNTHETIC_NOTE = "Stock sintético registrado; no garantiza el conteo físico."

def public_text(value, limit=160):
    text = " ".join(str(value or "").split())
    if not text or normalize(text) in {"none", "null", "undefined", "por configurar", "configurar en panel admin", "todo config"}:
        return ""
    if re.search(r"(?i)password|passwd|secret|token|api[_ -]?key|\.env|<|>|://|[\w.+-]+@[\w.-]+", text):
        return ""
    return text[:limit]

def number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) and result >= 0 else None
    except (TypeError, ValueError):
        return None

def money(value):
    result = number(value)
    return f"${result:.2f}" if result is not None else "precio no configurado / verificado"


def bolivares(value):
    result = number(value)
    if result is None:
        return None
    entero, decimales = f"{result:,.2f}".split(".")
    return f"Bs. {entero.replace(',', '.')},{decimales}"

CATEGORIAS_PLURAL = {"cauchos": "cauchos", "caucho": "cauchos", "baterias": "baterías", "bateria": "baterías",
                     "lubricantes": "lubricantes", "lubricante": "lubricantes", "aceites": "aceites"}


def plural_categoria(products):
    nombres = {normalize(item.get("categoria") or "") for item in products}
    if len(nombres) == 1:
        return CATEGORIAS_PLURAL.get(nombres.pop(), "opciones")
    return "opciones"


def stock_text(product):
    stock = product.get("stock")
    if stock is None:
        return "stock no verificado"
    if product.get("inventory_provenance", {}).get("synthetic_inventory_mode", False):
        return f"stock sintético registrado: {stock}"
    if stock <= 0:
        return "agotado"
    return "1 disponible" if stock == 1 else f"{stock} disponibles"


def price_text(product):
    price = product.get("precio")
    precio_bs = bolivares(product.get("precio_bs")) if product.get("mostrar_bs") else None
    if price is not None and precio_bs:
        return precio_bs
    if price is not None:
        return money(price)
    return "precio no configurado / verificado"


def product_line(product):
    name = public_text(product.get("nombre")) or "Producto"
    detalles = [price_text(product), stock_text(product)]
    if product.get("sucursal") and (product.get("stock") or 0) > 0:
        detalles.append(public_text(product["sucursal"]))
    return f"• **{name}**\n  " + " · ".join(detalles)

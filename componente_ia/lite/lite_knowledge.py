from __future__ import annotations

import difflib
import math
import re
import threading
import time

from .lite_entities import normalize, parse_tire_size

CORRECCIONES = {
    "aseite": "aceite", "azeite": "aceite", "aceyte": "aceite", "aceites": "aceite", "bateria": "bateria",
    "vateria": "bateria", "baterias": "bateria", "cuacho": "caucho", "cauchoz": "caucho", "kaucho": "caucho",
    "orario": "horario", "horarios": "horario", "garantia": "garantia", "garantias": "garantia",
    "presion": "presion", "precion": "presion", "alinacion": "alineacion", "alinear": "alineacion",
    "balanseo": "balanceo", "valanceo": "balanceo", "balancear": "balanceo", "rotar": "rotacion",
    "comprovante": "comprobante", "conprobante": "comprobante", "factura": "factura", "facturas": "factura",
    "kuanto": "cuanto", "cuanto": "cuanto", "kilometros": "km", "kilometro": "km", "kms": "km",
    "contrasena": "clave", "contraseña": "clave", "password": "clave", "delibery": "delivery", "deliveri": "delivery",
    "envio": "envio", "envios": "envio", "sintetico": "sintetico", "sintetiko": "sintetico", "mineral": "mineral",
    "neumatico": "caucho", "neumaticos": "caucho", "gomas": "caucho", "goma": "caucho", "cauchos": "caucho",
}
VOCABULARIO = sorted(set(CORRECCIONES.values()) | {
    "horario", "abren", "cierran", "garantia", "presion", "alineacion", "balanceo", "rotacion", "comprobante",
    "factura", "credito", "empresa", "delivery", "envio", "promocion", "puntos", "tarjeta", "registrar", "cuenta",
    "pedido", "orden", "estado", "aceite", "caucho", "bateria", "sintetico", "mineral", "viscosidad", "medida",
    "desgaste", "dibujo", "testigo", "cita", "turno", "soporte", "contacto", "telefono", "correo", "bolivares",
    "dolares", "moneda", "tasa", "devolucion", "reclamo", "iva", "filtro", "frenos", "refrigerante",
})


def corregir(texto):
    palabras = []
    for palabra in normalize(texto).split():
        limpia = re.sub(r"[^a-z0-9/.-]", "", palabra)
        if limpia in CORRECCIONES:
            palabras.append(CORRECCIONES[limpia])
            continue
        if len(limpia) >= 6 and not re.search(r"\d", limpia):
            cercana = difflib.get_close_matches(limpia, VOCABULARIO, n=1, cutoff=0.86)
            if cercana:
                palabras.append(cercana[0])
                continue
        palabras.append(limpia or palabra)
    return " ".join(palabras)


class ContextoNegocio:
    TTL = 120

    def __init__(self, conexion=None):
        self._conexion = conexion
        self._cache = {}
        self._lock = threading.Lock()

    def _consultar(self, clave, sql, datos=()):
        ahora = time.monotonic()
        with self._lock:
            guardado = self._cache.get(clave)
            if guardado and ahora - guardado[0] < self.TTL:
                return guardado[1]
        try:
            conexion = self._conexion
            if conexion is None:
                from model.connection import Connection
                conexion = Connection()
            filas = conexion.fetch_all("transalca", sql, datos) or []
        except Exception:
            filas = None
        with self._lock:
            self._cache[clave] = (ahora, filas)
        return filas

    def configuracion(self, clave):
        filas = self._consultar("config", "SELECT clave, valor FROM configuracion")
        for fila in filas or []:
            if fila.get("clave") == clave and str(fila.get("valor") or "").strip():
                return str(fila["valor"]).strip()
        return None

    def sucursales(self):
        return self._consultar("sucursales", "SELECT nombre_sucursal AS nombre, direccion_sucursal AS direccion, telefono_sucursal AS telefono "
                                             "FROM sucursales WHERE estado = 1 ORDER BY id_sucursal") or []

    def promociones(self):
        return self._consultar("promociones", "SELECT nombre_promocion AS nombre, descripcion_promocion AS descripcion, fecha_fin_promocion AS fin "
                                              "FROM promociones WHERE estado = 1 AND (fecha_inicio_promocion IS NULL OR fecha_inicio_promocion <= CURDATE()) "
                                              "AND (fecha_fin_promocion IS NULL OR fecha_fin_promocion >= CURDATE()) ORDER BY id_promocion") or []

    def servicios(self):
        return self._consultar("servicios", "SELECT nombre_servicio AS nombre, duracion_estimada AS duracion FROM servicios WHERE estado = 1") or []


def _lista(valores, limite=6):
    valores = [v for v in valores if v][:limite]
    if not valores:
        return ""
    if len(valores) == 1:
        return valores[0]
    return ", ".join(valores[:-1]) + " y " + valores[-1]


def _telefono(valor):
    digitos = re.sub(r"\D", "", valor or "")
    return f"{digitos[:4]}-{digitos[4:]}" if len(digitos) == 11 else (valor or "")


def explicar_medida(medida):
    tamano = parse_tire_size(medida)
    if not tamano:
        return None
    m = re.match(r"^(?:LT|P)?(\d{3})/(\d{2,3})R(\d{2}(?:\.5)?)", tamano)
    if not m:
        return (f"{tamano}: la cifra antes de la R indica el ancho o la medida comercial del caucho y el numero despues de la R es el "
                f"diametro del rin en pulgadas. La R significa construccion radial.")
    ancho, perfil, rin = int(m.group(1)), int(m.group(2)), float(m.group(3))
    pared = ancho * perfil / 100
    diametro = rin * 25.4 + 2 * pared
    return (f"{tamano}: {ancho} mm de ancho de banda, perfil {perfil} (la pared mide el {perfil}% del ancho, unos {pared:.0f} mm), "
            f"R de construccion radial y rin de {rin:g} pulgadas. El diametro total aproximado es de {diametro:.0f} mm "
            f"({diametro / 25.4:.1f} pulgadas). Para cambiar de medida conviene no variar el diametro mas de un 3%.")


def _horario(ctx):
    horario = ctx.configuracion("horario_atencion")
    return f"Nuestro horario de atencion es {horario.rstrip('.')}." if horario else None


def _contacto(ctx):
    correo = ctx.configuracion("email_empresa")
    telefono = ctx.configuracion("telefono_empresa")
    partes = []
    if telefono:
        partes.append(f"telefono/WhatsApp {_telefono(telefono)}")
    if correo:
        partes.append(f"correo {correo}")
    base = "Puedes escribirnos por " + _lista(partes) + "." if partes else "Puedes contactarnos desde la seccion Ayuda de tu cuenta."
    return base + " Si ya tienes cuenta, tambien puedes abrir un ticket en Ayuda y te respondemos alli."


def _garantia(ctx):
    texto = ctx.configuracion("politica_garantia")
    base = texto or "Los productos tienen garantia contra defectos de fabrica segun las condiciones de cada marca."
    return base + " Para hacerla valer trae el producto con tu numero de orden, o abre un ticket en Ayuda indicando la orden."


def _envios(ctx):
    texto = ctx.configuracion("politica_envios")
    return texto or "Las compras se retiran en la sucursal seleccionada al finalizar el pedido. Si necesitas otra opcion de entrega, consultanos por Ayuda."


def _promociones(ctx):
    promos = ctx.promociones()
    if promos is None:
        return None
    if not promos:
        return "En este momento no tenemos promociones activas. Revisa la seccion de promociones de la tienda, publicamos nuevas con frecuencia."
    partes = []
    for p in promos[:4]:
        fin = p.get("fin")
        hasta = f" (hasta el {fin:%d/%m/%Y})" if hasattr(fin, "strftime") else ""
        partes.append(f"{p['nombre']}{hasta}: {p.get('descripcion') or ''}".strip())
    return "Promociones vigentes: " + " | ".join(partes)


def _duraciones(ctx):
    servicios = ctx.servicios()
    if not servicios:
        return None
    vistos = {}
    for s in servicios:
        clave = normalize(s["nombre"]).split(" ")[0]
        if s.get("duracion") and clave not in vistos:
            vistos[clave] = f"{s['nombre'].split(' (')[0]}: {s['duracion']}"
    if not vistos:
        return None
    return "Tiempos estimados: " + "; ".join(list(vistos.values())[:6]) + ". El tiempo real depende de la cola de trabajo del dia."


def _sucursales_corto(ctx):
    nombres = [s["nombre"] for s in ctx.sucursales()]
    return _lista(nombres)


TEMAS = [
    ("capacidades", [r"\bque (?:puedes|sabes) hacer\b", r"\b(?:en que|como) me (?:puedes )?ayudar", r"^(?:ayuda|menu|opciones)\b", r"\bquien eres\b", r"\beres (?:un )?(?:bot|robot|humano|persona)\b"],
     lambda ctx: "Soy el asistente virtual de Transalca. Puedo ayudarte con precios y disponibilidad de cauchos, aceites y baterias, "
                 "servicios y sus tiempos, metodos de pago, sucursales, promociones, como comprar en linea, subir tu comprobante, "
                 "credito para empresas y consejos de mantenimiento como presion de cauchos o cambio de aceite."),
    ("gracias", [r"^(?:muchas )?gracias\b", r"\bmil gracias\b", r"^(?:ok|okey|listo|perfecto|excelente|chevere|fino)[.! ]*(?:gracias)?[.! ]*$"],
     lambda ctx: "Con gusto. Si necesitas algo mas sobre cauchos, aceites, baterias o servicios, aqui estoy."),
    ("despedida", [r"^(?:chao|adios|hasta luego|nos vemos|bye)\b"],
     lambda ctx: "Hasta luego, gracias por escribir a Transalca. Te esperamos en nuestras sucursales."),
    ("horario", [r"\bhorario\b", r"\b(?:a que hora|hasta que hora|desde que hora)\b", r"\b(?:abren|cierran|atienden|trabajan|abierto|abiertos)\b.{0,30}\b(?:sabados?|domingos?|hoy|manana|feriados?|diciembre|24|31|fines? de semana)\b", r"\bestan abiertos\b"],
     _horario),
    ("contacto", [r"\b(?:telefono|whatsapp|numero de contacto|correo|email|contactar|contacto|comunicarme|hablar con (?:alguien|una persona|un asesor))\b", r"\bsoporte\b"],
     _contacto),
    ("garantia", [r"\bgarantia\b", r"\b(?:chichon|defecto de fabrica|salio malo|salio mala|se dano)\b"],
     _garantia),
    ("devoluciones", [r"\b(?:devolucion|devolver|reembolso|cambiar (?:el|un) producto|reclamo)\b"],
     lambda ctx: "Si un producto presenta un problema, abre un ticket en Ayuda indicando el numero de orden y el detalle; el equipo revisa el caso y te indica el procedimiento. Los productos deben conservar su estado original para un cambio."),
    ("envios", [r"\b(?:delivery|envio|envian|despacho|despachan|llevan a domicilio|a domicilio|mandan)\b"],
     _envios),
    ("promociones", [r"\b(?:promocion|promociones|ofertas?|descuentos?|rebajas?)\b"],
     _promociones),
    ("fidelidad", [r"\b(?:tarjeta de fidelidad|puntos|acumular|canjear|canje)\b"],
     lambda ctx: "Con la tarjeta de fidelidad acumulas puntos en servicios como el cambio de aceite: se suma un punto al escanear el codigo QR en caja y al completar los puntos requeridos el siguiente servicio es gratis. Puedes ver tus puntos desde tu cuenta."),
    ("comprar", [r"\bcomo (?:compro|comprar|hago (?:una |el )?(?:compra|pedido)|pido|hago para comprar)\b", r"\b(?:comprar|compra) (?:en linea|online|por la pagina|por la web)\b", r"\bpasos para comprar\b"],
     lambda ctx: "Para comprar en linea: 1) inicia sesion o registrate, 2) agrega los productos o servicios al carrito, 3) elige la sucursal y el metodo de pago, "
                 "4) confirma el pedido y sube la foto del comprobante si pagaste por transferencia, pago movil, Zelle o Binance. Luego sigues el estado en Mis pedidos."),
    ("comprobante", [r"\bcomprobante\b", r"\b(?:subir|cargar|adjuntar|enviar) (?:el |la )?(?:pago|captura|referencia|foto del pago)\b"],
     lambda ctx: "El comprobante se sube al finalizar la compra desde el carrito, con una foto o captura clara donde se vea la referencia y el monto. "
                 "Si te da error, verifica que sea una imagen JPG o PNG de menos de 5 MB. Nunca envies datos bancarios por este chat."),
    ("estado_pedido", [r"\b(?:estado|status) de (?:mi|la|el) (?:pedido|orden|compra|pago)\b", r"\b(?:mi|el) (?:pedido|pago|orden) (?:sigue|esta|aparece) (?:pendiente|en espera)\b", r"\bcuanto (?:tarda|tardan|demora|demoran) (?:en )?(?:aprobar|verificar|validar)\b", r"\bya (?:pague|pagué|transferi)\b"],
     lambda ctx: "Puedes ver el estado de tu pedido en Mis pedidos. Los pagos por transferencia o pago movil se verifican en horario de atencion, normalmente en pocas horas; "
                 "al aprobarse recibes una notificacion. Si lleva mucho tiempo pendiente, abre un ticket en Ayuda con el numero de orden."),
    ("credito", [r"\b(?:credito|a credito|financiamiento|cuotas|pagar despues)\b"],
     lambda ctx: "El credito esta disponible para empresas registradas con linea aprobada: el limite y los dias de pago (15 o 30) se asignan segun el perfil de la empresa. "
                 "Al elegir Credito Empresarial en el carrito el pedido queda registrado y se paga antes del vencimiento. Para solicitar una linea, contactanos por Ayuda."),
    ("factura", [r"\b(?:factura|rif|iva|nota de entrega)\b"],
     lambda ctx: "Emitimos factura con los datos del cliente registrado; si compras como empresa, registra la empresa con su RIF para que la factura salga a su nombre. "
                 "Los precios publicados ya consideran la tasa del dia segun la moneda que elijas."),
    ("moneda", [r"\b(?:en bolivares|en bs|en dolares|tasa (?:del dia|bcv|de cambio)|a que tasa|cambiar (?:la )?moneda|precio en bs)\b"],
     lambda ctx: "Los precios se muestran en dolares por defecto; desde el menu de tu perfil puedes elegir Ver precios en bolivares y la tienda los calcula con la tasa del dia. "
                 "Si pagas en bolivares el monto se calcula a la tasa BCV vigente al momento de la compra."),
    ("cuenta", [r"\bcomo (?:me registro|registrarme|crear (?:una )?cuenta|creo (?:una )?cuenta|abro (?:una )?cuenta)\b", r"\b(?:olvide|recuperar|cambiar|restablecer) (?:mi |la )?clave\b", r"\bno puedo (?:entrar|iniciar sesion|ingresar)\b"],
     lambda ctx: "Para crear tu cuenta entra a Registrarse con tu cedula, correo y un telefono que empiece por 0412, 0414, 0416, 0422, 0424 o 0426. "
                 "Si olvidaste la clave usa Olvide mi contrasena en el inicio de sesion y te llegara un enlace al correo registrado."),
    ("cita", [r"\b(?:cita|agendar|turno|reservar|apartar)\b", r"\b(?:hay que|tengo que) (?:hacer cola|esperar)\b"],
     lambda ctx: "No hace falta cita: los servicios se atienden por orden de llegada en " + (_sucursales_corto(ctx) or "nuestras sucursales") +
                 ". Si compras el servicio en linea, al llegar solo indicas tu numero de orden y se asigna un mecanico."),
    ("duracion", [r"\bcuanto (?:tiempo )?(?:tarda|tardan|dura|duran|se tarda|se demora|demora)\b", r"\bcuanto tiempo\b"],
     _duraciones),
    ("traer_productos", [r"\b(?:llevo|traigo|traer|llevar) (?:mis|mi|los|el) (?:propios? )?(?:cauchos|caucho|aceite|repuestos)\b"],
     lambda ctx: "Si, puedes traer tus propios cauchos o aceite y te hacemos el servicio de montura, balanceo o cambio de aceite cobrando solo la mano de obra. La garantia del producto en ese caso la da quien lo vendio."),
    ("presion", [r"\bpresion\b", r"\b(?:cuantas|cuantos) (?:libras|psi)\b", r"\bpsi\b", r"\binflar\b"],
     lambda ctx: "La presion correcta la indica el fabricante en la etiqueta del marco de la puerta del conductor o en el manual; en carros livianos suele estar entre 30 y 35 psi y en camionetas entre 32 y 40 psi. "
                 "Revisala en frio una vez al mes. Con carga o viajes largos se sube un poco segun el manual."),
    ("cambio_aceite", [r"\bcada cuanto\b.{0,30}\baceite\b", r"\baceite\b.{0,30}\bcada cuanto\b", r"\bcuando (?:cambio|cambiar|toca cambiar) (?:el )?aceite\b", r"\bcuantos km\b.{0,20}\baceite\b", r"\bcuantos litros\b"],
     lambda ctx: "Como referencia: aceite mineral cada 5.000 km, semisintetico cada 7.000 km y sintetico cada 10.000 km, o cada 6 meses lo que ocurra primero. "
                 "La mayoria de los carros usa entre 4 y 5 litros; siempre cambia el filtro de aceite en cada servicio y respeta la viscosidad del manual."),
    ("tipo_aceite", [r"\b(?:mineral|semisintetico|semi sintetico|sintetico)\b.{0,40}\b(?:diferencia|mejor|cual|conviene|vs|o)\b", r"\b(?:diferencia|mejor|conviene)\b.{0,40}\b(?:mineral|sintetico)\b", r"\bque (?:aceite|viscosidad) (?:le )?(?:pongo|uso|usar|recomiendas|recomienda|lleva|necesita|es mejor)\b", r"\b\d{1,2}w\d{2}\b.{0,30}\b(?:significa|quiere decir|diferencia|o el|vs)\b", r"\bviscosidad\b"],
     lambda ctx: "El numero antes de la W indica que tan fluido es el aceite en frio (menor es mejor arranque) y el de despues su espesor a temperatura de trabajo. "
                 "El 20W50 y 15W40 mineral se usan mucho en motores con kilometraje alto y clima caliente; el 5W30 o 5W20 sintetico en motores modernos. Usa siempre la viscosidad del manual de tu vehiculo."),
    ("cambio_caucho", [r"\bcuando (?:cambio|cambiar|toca cambiar|debo cambiar) (?:los |las )?caucho", r"\bcada cuanto\b.{0,30}\bcaucho\b", r"\b(?:testigo|desgaste|dibujo|liso|lisos|profundidad)\b", r"\bduran (?:los )?caucho"],
     lambda ctx: "Cambia los cauchos cuando el dibujo llegue a 1,6 mm (el testigo de desgaste queda al ras), si tienen chichones, grietas o mas de 5 o 6 anos de fabricacion. "
                 "En promedio duran entre 40.000 y 60.000 km segun el uso. Rotarlos cada 10.000 km ayuda a que se gasten parejo."),
    ("alineacion_balanceo", [r"\b(?:alineacion|balanceo)\b.{0,40}\b(?:diferencia|para que sirve|que es|cada cuanto|cuando)\b", r"\b(?:diferencia|para que sirve|que es|cada cuanto|cuando)\b.{0,40}\b(?:alineacion|balanceo)\b", r"\b(?:vibra|vibracion|se jala|jala hacia|tira hacia|se va hacia)\b"],
     lambda ctx: "La alineacion ajusta los angulos de las ruedas para que el carro vaya derecho y los cauchos no se gasten de un lado; el balanceo equilibra el peso de cada rueda para eliminar vibraciones en el volante. "
                 "Se recomienda alinear cada 10.000 km o al cambiar cauchos, y balancear siempre que se monta un caucho. Si el carro se jala o vibra, conviene revisar ambos."),
    ("rotacion", [r"\brotacion\b.{0,30}\b(?:que es|para que|cada cuanto|cuando)\b", r"\b(?:que es|para que|cada cuanto)\b.{0,30}\brotacion\b"],
     lambda ctx: "La rotacion consiste en cambiar los cauchos de posicion (delanteros atras y viceversa) para que el desgaste sea uniforme. Se recomienda cada 8.000 a 10.000 km."),
    ("bateria_consejos", [r"\bbateria\b.{0,40}\b(?:dura|duran|vida util|cuando cambiar|sintomas|se descarga|no prende|no arranca|cada cuanto)\b", r"\b(?:no prende|no arranca|se descarga|arranca lento)\b", r"\b(?:amperaje|amperios|cca)\b.{0,30}\b(?:que|cual|significa|necesito)\b"],
     lambda ctx: "Una bateria dura en promedio entre 2 y 3 anos. Sintomas de cambio: arranque lento, luces debiles o que se descargue de un dia para otro. "
                 "Elige el mismo grupo (tamano y posicion de bornes) y un amperaje igual o mayor al original. Podemos medirla en sucursal sin costo antes de cambiarla."),
    ("frenos", [r"\b(?:frenos?|pastillas|bandas|discos)\b"],
     lambda ctx: "Revisa las pastillas de freno cada 10.000 km; si escuchas chillido al frenar o el pedal se siente largo, conviene una revision. En Transalca nos especializamos en cauchos, lubricacion y baterias; para frenos te podemos orientar en sucursal."),
]

COMPILADOS = [(tema, [re.compile(p) for p in patrones], respuesta) for tema, patrones, respuesta in TEMAS]
FUERTES = {"capacidades", "gracias", "despedida", "horario", "garantia", "devoluciones", "envios", "promociones", "fidelidad",
           "comprar", "comprobante", "estado_pedido", "credito", "factura", "cuenta", "cita", "duracion", "traer_productos",
           "presion", "cambio_aceite", "tipo_aceite", "cambio_caucho", "alineacion_balanceo", "rotacion", "bateria_consejos", "moneda"}
EXPLICAR_MEDIDA = re.compile(r"\b(?:que significa|que quiere decir|como (?:se )?lee|como leo|explica(?:me)?|significado|que es)\b")


class BaseConocimiento:
    def __init__(self, contexto=None):
        self.contexto = contexto or ContextoNegocio()

    def buscar(self, mensaje, entidades=None):
        texto = corregir(mensaje)
        entidades = entidades or {}
        if entidades.get("tire_size") and EXPLICAR_MEDIDA.search(texto):
            respuesta = explicar_medida(entidades["tire_size"])
            if respuesta:
                return "medida_caucho", respuesta, True
        mejores = []
        for tema, patrones, respuesta in COMPILADOS:
            aciertos = sum(1 for p in patrones if p.search(texto))
            if aciertos:
                mejores.append((aciertos, tema in FUERTES, -len(mejores), tema, respuesta))
        if not mejores:
            return None
        mejores.sort(reverse=True)
        _, fuerte, _, tema, respuesta = mejores[0]
        try:
            texto_respuesta = respuesta(self.contexto)
        except Exception:
            texto_respuesta = None
        if not texto_respuesta:
            return None
        return tema, texto_respuesta, fuerte


def precio_bs(precio_tienda, tasa_bcv):
    try:
        valor = float(precio_tienda) * float(tasa_bcv)
    except (TypeError, ValueError):
        return None
    return valor if math.isfinite(valor) and valor > 0 else None

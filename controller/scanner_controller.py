from flask import Blueprint, request, jsonify, session, send_file
from model.scoped import scoped
from model.order_model import OrderModel
from model.scanner_model import ScannerModel
from model.notification_model import NotificationModel
from model.payment_model import PaymentModel

import qrcode
import io


scanner_bp = Blueprint('scanner', __name__)
model = scoped(ScannerModel)
notification_model = scoped(NotificationModel)
payment_model = scoped(PaymentModel)

TIPOS_VALIDACION = ('validar_pago', 'factura')
RESPUESTAS_VALIDACION = ('aprobar', 'rechazar')


def _positive_id(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, float):
        if not value.is_integer():
            return None
        value = int(value)
    if isinstance(value, str):
        value = value.strip()
        if not value.isdigit():
            return None
    if not isinstance(value, (int, str)):
        return None
    number = int(value)
    return number if 0 < number <= 2147483647 else None



def _is_employee():
    return session.get('user_tipo') in ['empleado', 'admin', 'vendedor', 'mecanico', 'soporte']


@scanner_bp.route('/scan', methods=['POST'])
def scan_qr():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "Debe iniciar sesion para escanear"}), 401

        data = request.get_json() or {}
        raw = data.get('raw') or data.get('codigo') or ''
        if isinstance(raw, int) and not isinstance(raw, bool):
            raw = str(raw)
        if not isinstance(raw, str):
            return jsonify({"status": "error", "message": "El codigo QR no es valido."}), 400

        qr, error = model.ejecutar("resolve_qr_from_raw", raw)
        if error:
            return jsonify({"status": "error", "message": error}), 400

        source = data.get('source') or ''
        is_emp = _is_employee()
        if is_emp and source != 'client':
            result = model.ejecutar("process_scan_for_employee", qr)
        elif session.get('user_tipo') == 'cliente' or source == 'client':
            result = model.ejecutar("process_scan_for_client", qr, session.get('user_cedula'))
        elif is_emp:
            result = model.ejecutar("process_scan_for_employee", qr)
        else:
            return jsonify({"status": "error", "message": "Tipo de usuario no permitido"}), 403

        qr_id = qr.get('id') or qr.get('id_qr_code')
        return jsonify({
            "status": "success",
            "message": result.get('message', 'QR procesado'),
            "data": {
                "qr_id": qr_id,
                "qr_tipo": qr.get('tipo'),
                "qr_utilidad": qr.get('utilidad'),
                **result
            }
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500





@scanner_bp.route('/promotions', methods=['GET'])
def scanner_promotions():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        if not _is_employee():
            return jsonify({"status": "error", "message": "Solo empleados"}), 403

        return jsonify({"status": "success", "data": model.ejecutar("get_active_promotions")})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@scanner_bp.route('/invoice/<int:order_id>/image', methods=['GET'])
def invoice_qr_image(order_id):
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401

        order = model.ejecutar("get_order_full", order_id)
        if not order:
            return jsonify({"status": "error", "message": "Orden no encontrada"}), 404

        if session.get('user_tipo') == 'cliente' and order.get('cliente_cedula') != session.get('user_cedula'):
            return jsonify({"status": "error", "message": "Sin permisos para esta factura"}), 403

        if str(order.get('estado') or '').lower() not in ('aprobada', 'aprobado', 'verificado', 'pagado'):
            return jsonify({"status": "error", "message": "El QR de factura solo esta disponible cuando el pago esta aprobado."}), 403

        qr_obj = model.ejecutar("ensure_invoice_qr", order_id)
        if not qr_obj:
            return jsonify({"status": "error", "message": "No se pudo generar QR de factura"}), 500

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )

        contenido = request.host_url.rstrip('/') + f"/scanner?qr={qr_obj['id']}"
        qr.add_data(contenido)
        qr.make(fit=True)
        if not qr_obj:
            return jsonify({"status": "error", "message": "No se pudo generar QR de factura"}), 500

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )

        contenido = request.host_url.rstrip('/') + f"/scanner?qr={qr_obj['id']}"
        qr.add_data(contenido)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)

        return send_file(img_byte_arr, mimetype='image/png')
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@scanner_bp.route('/solicitar-validacion', methods=['POST'])
def solicitar_validacion():
    try:
        if 'user_cedula' not in session:
            return jsonify({"status": "error", "message": "Debe iniciar sesion para solicitar validacion"}), 401

        data = request.get_json() or {}
        orden_id = _positive_id(data.get('orden_id'))
        tipo = data.get('tipo') or 'validar_pago'

        if not orden_id:
            return jsonify({"status": "error", "message": "ID de orden requerido"}), 400
        if tipo not in TIPOS_VALIDACION:
            return jsonify({"status": "error", "message": "Tipo de validacion no valido."}), 400

        orden = model.ejecutar("get_order_basic", orden_id)
        if not orden:
            return jsonify({"status": "error", "message": "La orden no existe"}), 404
        if orden['cliente_cedula'] != session['user_cedula']:
            return jsonify({"status": "error", "message": "No autorizado para esta orden"}), 403

        comp = model.ejecutar("latest_comprobante", orden_id)
        if not comp:
            return jsonify({"status": "error", "message": "La orden no tiene comprobante de pago registrado."}), 400

        existing = model.ejecutar("pending_validation_for_order", orden_id)
        if existing:
            return jsonify({"status": "success", "message": "Ya existe una solicitud de validacion pendiente."})

        model.ejecutar("create_validation_request", tipo, comp['id_comprobante_pago'])

        return jsonify({"status": "success", "message": "Solicitud de validacion enviada al administrador."})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo procesar la solicitud"}), 500


@scanner_bp.route('/solicitudes-pendientes', methods=['GET'])
def get_solicitudes_pendientes():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        if not _is_employee():
            return jsonify({"status": "error", "message": "Solo empleados"}), 403

        reqs = model.ejecutar("get_pending_validations")

        result = []
        for r in reqs:
            orden = model.ejecutar("get_order_full", r['orden_venta_id'])
            if not orden:
                continue

            comprobante_img = r.get('imagen_url')

            client = orden.get('cliente') or {}

            result.append({
                "id": r['id'],
                "tipo": r['tipo'],
                "orden_venta_id": r['orden_venta_id'],
                "cliente_cedula": orden.get('cliente_cedula', ''),
                "cliente_nombre": f"{client.get('nombre', '')} {client.get('apellido', '')}",
                "cliente_email": client.get('email', ''),
                "cliente_telefono": client.get('telefono', ''),
                "total": float(orden.get('total', 0)),
                "estado_orden": orden.get('estado', ''),
                "fecha_orden": str(orden.get('fecha', '')),
                "metodo_pago": orden.get('metodo_pago_nombre', ''),
                "comprobante_img": comprobante_img,
                "detalles": orden.get('detalles', []),
                "created_at": r['created_at'].isoformat() if hasattr(r['created_at'], 'isoformat') else str(r['created_at'])
            })

        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudieron obtener las solicitudes"}), 500


@scanner_bp.route('/responder-validacion', methods=['POST'])
def responder_validacion():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        if not _is_employee():
            return jsonify({"status": "error", "message": "Solo empleados"}), 403

        data = request.get_json() or {}
        solicitud_id = _positive_id(data.get('solicitud_id'))
        respuesta = data.get('respuesta')

        if not solicitud_id or not respuesta:
            return jsonify({"status": "error", "message": "Datos incompletos"}), 400
        if respuesta not in RESPUESTAS_VALIDACION:
            return jsonify({"status": "error", "message": "Respuesta no valida."}), 400

        req = model.ejecutar("get_validation_by_id", solicitud_id)
        if not req:
            return jsonify({"status": "error", "message": "Solicitud no encontrada"}), 404
        if str(req.get('estado') or 'pendiente') != 'pendiente':
            return jsonify({"status": "error", "message": "Esta solicitud ya fue respondida."}), 400

        orden_id = req['orden_venta_id']
        orden = model.ejecutar("order_client_cedula", orden_id)
        comprobante = payment_model.ejecutar("get_by_id", req['comprobante_pago_id'])
        if respuesta == 'aprobar':
            if comprobante and comprobante.get('estado') != 'verificado':
                payment_model.ejecutar("approve", req['comprobante_pago_id'], session.get('user_cedula'))
                if orden:
                    notification_model.ejecutar("notify_payment_status", orden.get('cliente_cedula'), orden_id, True)
            model.ejecutar("set_validation_status", solicitud_id, 'aprobada')
            msg = "Validacion aprobada con exito."
        else:
            if req['tipo'] == 'validar_pago' and comprobante and comprobante.get('estado') == 'pendiente':
                payment_model.ejecutar("reject", req['comprobante_pago_id'], session.get('user_cedula'), 'Validacion de pago rechazada por el equipo.')
                if orden:
                    notification_model.ejecutar("notify_payment_status", orden.get('cliente_cedula'), orden_id, False, 'Validacion de pago rechazada por el equipo.')
            model.ejecutar("set_validation_status", solicitud_id, 'rechazada')
            msg = "Validacion rechazada."

        return jsonify({"status": "success", "message": msg})
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "Error al procesar respuesta"}), 500


@scanner_bp.route('/alerta-vista', methods=['POST'])
def alerta_vista():
    try:
        if 'user_id' not in session:
            return jsonify({"status": "error", "message": "No autorizado"}), 401
        if not _is_employee():
            return jsonify({"status": "error", "message": "Solo empleados"}), 403

        data = request.get_json() or {}
        solicitud_id = _positive_id(data.get('solicitud_id'))
        if not solicitud_id:
            return jsonify({"status": "error", "message": "ID de solicitud requerido"}), 400

        model.ejecutar("mark_alert_seen", solicitud_id)
        return jsonify({"status": "success", "message": "Alerta marcada como vista."})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo marcar la alerta"}), 500


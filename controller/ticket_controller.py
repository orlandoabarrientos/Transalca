from flask import Blueprint, request, jsonify, session
from model.scoped import scoped
from model.ticket_model import TicketModel
from model.notification_model import NotificationModel
from controller._guards import can_access_client, deny, is_employee, is_own_cedula, require_login, staff_can
from config.constants import ESTADOS_TICKET, PRIORIDADES_TICKET, validate_choice

ticket_bp = Blueprint('ticket_bp', __name__)
model = scoped(TicketModel)
notif_model = scoped(NotificationModel)

TICKET_READ = (('tickets', 'leer'),)
TICKET_CREATE = (('tickets', 'crear'),)
TICKET_REPLY = (('tickets', 'actualizar'), ('tickets', 'crear'))
MAX_SUBJECT = 300
MAX_MESSAGE = 5000


def _wants_own_tickets():
    return str(request.args.get('mine') or '').strip().lower() in ('1', 'true', 'si')


def _notify_client(ticket, tid, mensaje):
    try:
        user = model.ejecutar("user_id_by_cedula", ticket['cliente_cedula'])
        if user:
            notif_model.ejecutar("notify_ticket_update", user['id'], tid, mensaje)
    except Exception:
        pass


@ticket_bp.route('/', methods=['GET'])
def get_all():
    try:
        auth = require_login()
        if auth:
            return auth
        estado = request.args.get('estado')
        prioridad = request.args.get('prioridad')
        cliente = request.args.get('cliente')
        if estado:
            validate_choice(estado, ESTADOS_TICKET, 'estado')
        if prioridad:
            validate_choice(prioridad, PRIORIDADES_TICKET, 'prioridad')
        if _wants_own_tickets() or not staff_can(*TICKET_READ):
            return jsonify({"status": "success", "data": model.ejecutar("get_by_cliente", session.get('user_cedula'))})
        if cliente:
            return jsonify({"status": "success", "data": model.ejecutar("get_by_cliente", cliente)})
        return jsonify({"status": "success", "data": model.ejecutar("get_all", estado, prioridad)})
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@ticket_bp.route('/<int:tid>', methods=['GET'])
def get_one(tid):
    try:
        auth = require_login()
        if auth:
            return auth
        t = model.ejecutar("get_by_id", tid)
        if not t:
            return jsonify({"status": "error", "message": "Ticket no encontrado."}), 404
        if not can_access_client(t.get('cliente_cedula'), *TICKET_READ):
            return deny()
        return jsonify({"status": "success", "data": t})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@ticket_bp.route('/', methods=['POST'])
def create():
    try:
        auth = require_login()
        if auth:
            return auth
        data = request.get_json() or {}
        requested = str(data.get('cliente_cedula') or '').strip()
        if not requested or not staff_can(*TICKET_CREATE):
            requested = session.get('user_cedula')
        data['cliente_cedula'] = requested
        asunto = data.get('asunto')
        if not requested or not isinstance(asunto, str) or not asunto.strip():
            return jsonify({"status": "error", "message": "Datos incompletos."}), 400
        if len(asunto.strip()) > MAX_SUBJECT:
            return jsonify({"status": "error", "message": f"El asunto no puede superar {MAX_SUBJECT} caracteres."}), 400
        descripcion = data.get('descripcion')
        if descripcion is not None and not isinstance(descripcion, str):
            return jsonify({"status": "error", "message": "La descripcion no es valida."}), 400
        if descripcion and len(descripcion) > MAX_MESSAGE:
            return jsonify({"status": "error", "message": f"La descripcion no puede superar {MAX_MESSAGE} caracteres."}), 400
        data['prioridad'] = data.get('prioridad') or 'media'
        validate_choice(data['prioridad'], PRIORIDADES_TICKET, 'prioridad')
        tid = model.ejecutar("create", data)
        return jsonify({"status": "success", "message": "Ticket registrado correctamente.", "id": tid}), 201
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@ticket_bp.route('/<int:tid>/status', methods=['PUT'])
def update_status(tid):
    try:
        auth = require_login()
        if auth:
            return auth
        if not is_employee():
            return deny()
        data = request.get_json() or {}
        estado = data.get('estado')
        validate_choice(estado, ESTADOS_TICKET, 'estado')
        ticket = model.ejecutar("get_by_id", tid)
        if not ticket:
            return jsonify({"status": "error", "message": "Ticket no encontrado."}), 404
        model.ejecutar("update_status", tid, estado)
        _notify_client(ticket, tid, f"Su ticket '{ticket['asunto']}' cambio a: {estado}")
        return jsonify({"status": "success", "message": "Estado modificado correctamente."})
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@ticket_bp.route('/<int:tid>/reply', methods=['POST'])
def reply(tid):
    try:
        auth = require_login()
        if auth:
            return auth
        ticket = model.ejecutar("get_by_id", tid)
        if not ticket:
            return jsonify({"status": "error", "message": "Ticket no encontrado."}), 404
        if not can_access_client(ticket.get('cliente_cedula'), *TICKET_REPLY):
            return deny()
        if str(ticket.get('estado') or '').lower() in ('resuelto', 'cerrado'):
            return jsonify({"status": "error", "message": "El ticket esta cerrado y no admite nuevas respuestas."}), 400
        data = request.get_json() or {}
        mensaje = data.get('mensaje')
        if not isinstance(mensaje, str) or not mensaje.strip():
            return jsonify({"status": "error", "message": "Mensaje requerido."}), 400
        if len(mensaje) > MAX_MESSAGE:
            return jsonify({"status": "error", "message": f"El mensaje no puede superar {MAX_MESSAGE} caracteres."}), 400
        es_del_cliente = is_own_cedula(ticket.get('cliente_cedula'))
        rid = model.ejecutar("add_response", {
            'ticket_id': tid,
            'autor_id': session.get('user_id'),
            'autor_tipo': 'cliente' if es_del_cliente else 'admin',
            'mensaje': mensaje,
            'adjunto_url': None
        })
        if not es_del_cliente:
            _notify_client(ticket, tid, f"Soporte respondio su ticket '{ticket['asunto']}'")
        return jsonify({"status": "success", "message": "Respuesta enviada correctamente.", "id": rid}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500


@ticket_bp.route('/stats', methods=['GET'])
def stats():
    try:
        auth = require_login()
        if auth:
            return auth
        if not is_employee():
            return deny()
        return jsonify({"status": "success", "data": model.ejecutar("count_by_estado")})
    except Exception as e:
        return jsonify({"status": "error", "message": "No se pudo completar la solicitud."}), 500

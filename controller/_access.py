from flask import jsonify

from controller._guards import has_any_permission, is_admin, is_employee

PUBLIC = 'public'
LOGIN = 'login'
STAFF = 'staff'


def R(*modulos):
    return tuple((m, 'leer') for m in modulos)


def C(*modulos):
    return tuple((m, 'crear') for m in modulos)


def U(*modulos):
    return tuple((m, 'actualizar') for m in modulos)


def D(*modulos):
    return tuple((m, 'eliminar') for m in modulos)


ACCESS = {
    'asistente_ia.learning_admin_panel': PUBLIC,
    'asistente_ia.operator_feedback': PUBLIC,
    'asistente_ia.healthcheck': PUBLIC,
    'asistente_ia.learning_metrics': PUBLIC,
    'asistente_ia.procesar_mensaje': PUBLIC,
    'asistente_ia.metrics': PUBLIC,
    'asistente_ia.reset_lite_session': PUBLIC,
    'asistente_ia.shadow_candidate': PUBLIC,
    'asistente_ia.shadow_healthcheck': PUBLIC,

    'backup.list_backups': R('respaldos'),
    'backup.create_backup': C('respaldos'),
    'backup.delete': D('respaldos'),
    'backup.download': R('respaldos'),
    'backup.restore_backup': U('respaldos'),
    'backup.restore_latest': U('respaldos'),
    'backup.upload_backup': U('respaldos'),

    'bitacora.get_all': R('bitacora'),
    'bitacora.filter_by_date': R('bitacora'),
    'bitacora.get_by_module': R('bitacora'),
    'bitacora.search': R('bitacora'),
    'bitacora.get_by_user': R('bitacora'),

    'brands.get_all': STAFF,
    'brands.get_one': STAFF,
    'brands.get_active': LOGIN,
    'brands.check_unique': STAFF,
    'brands.create': C('marcas'),
    'brands.update': U('marcas'),
    'brands.delete': D('marcas'),
    'brands.toggle': U('marcas') + D('marcas'),

    'categories.get_all': STAFF,
    'categories.get_one': STAFF,
    'categories.get_active': PUBLIC,
    'categories.check_unique': STAFF,
    'categories.create': C('categorias'),
    'categories.update': U('categorias'),
    'categories.delete': D('categorias'),
    'categories.toggle': U('categorias') + D('categorias'),

    'client_admin.get_all': R('clientes', 'empresas', 'servicio_mecanico'),
    'client_admin.get_stats': R('clientes'),
    'client_admin.check_unique': STAFF,
    'client_admin.get_one': LOGIN,
    'client_admin.create': C('clientes'),
    'client_admin.update': U('clientes'),
    'client_admin.toggle': U('clientes') + D('clientes'),
    'client_admin.get_vehicles': LOGIN,
    'client_admin.add_vehicle': LOGIN,
    'client_admin.update_vehicle': LOGIN,
    'client_admin.delete_vehicle': LOGIN,

    'commission_bp.get_all': R('comisiones'),
    'commission_bp.get_one': R('comisiones'),
    'commission_bp.summary': R('comisiones'),
    'commission_bp.create': C('comisiones'),
    'commission_bp.auto_create': C('comisiones'),
    'commission_bp.update_percentage': U('comisiones'),

    'companies.get_all': R('empresas', 'creditos'),
    'companies.stats': R('empresas'),
    'companies.check_unique': STAFF,
    'companies.get_one': LOGIN,
    'companies.create': C('empresas'),
    'companies.update': U('empresas'),
    'companies.delete': U('empresas') + D('empresas'),
    'companies.add_representative': C('empresas') + U('empresas'),
    'companies.toggle_representative': U('empresas') + D('empresas'),

    'credit.get_all': R('creditos'),
    'credit.stats': R('creditos'),
    'credit.get_payments': R('creditos'),
    'credit.create_credit': C('creditos'),
    'credit.update_status': U('creditos'),
    'credit.update_dates': U('creditos'),
    'credit.mark_paid': U('creditos'),
    'credit.register_payment': U('creditos'),
    'credit.revert_last_payment': U('creditos'),
    'credit.anular_credit': U('creditos') + D('creditos'),

    'inventory.get_all': R('stock'),
    'inventory.low_stock': R('stock'),
    'inventory.update_stock': U('stock'),
    'inventory.get_sales_orders': R('ordenes', 'stock', 'servicio_mecanico'),
    'inventory.get_sales_order': R('ordenes', 'stock', 'servicio_mecanico'),

    'mechanics.get_all': R('mecanicos', 'servicio_mecanico', 'reportes'),
    'mechanics.get_one': R('mecanicos', 'servicio_mecanico', 'reportes'),
    'mechanics.get_history': R('mecanicos', 'comisiones'),
    'mechanics.check_unique': STAFF,
    'mechanics.create': C('mecanicos'),
    'mechanics.update': U('mecanicos'),
    'mechanics.delete': D('mecanicos'),

    'modulos.get_all': R('modulos'),
    'modulos.get_one': R('modulos'),
    'modulos.check_unique': R('modulos'),
    'modulos.permissions_list': R('roles', 'modulos'),
    'modulos.sidebar': LOGIN,
    'modulos.create': C('modulos'),
    'modulos.update': U('modulos'),
    'modulos.delete': D('modulos'),

    'notification_bp.get_notifications': LOGIN,
    'notification_bp.get_unread': LOGIN,
    'notification_bp.count_unread': LOGIN,
    'notification_bp.mark_read': LOGIN,
    'notification_bp.mark_all_read': LOGIN,
    'notification_bp.delete_notification': LOGIN,

    'orders.get_cart': LOGIN,
    'orders.cart_count': LOGIN,
    'orders.add_to_cart': LOGIN,
    'orders.update_cart': LOGIN,
    'orders.remove_from_cart': LOGIN,
    'orders.clear_cart': LOGIN,
    'orders.checkout': LOGIN,
    'orders.my_orders': LOGIN,
    'orders.get_order': LOGIN,

    'payment_methods.get_all': R('metodos_pago', 'reportes'),
    'payment_methods.get_one': R('metodos_pago', 'reportes'),
    'payment_methods.get_active': LOGIN,
    'payment_methods.check_unique': STAFF,
    'payment_methods.create': C('metodos_pago'),
    'payment_methods.update': U('metodos_pago'),
    'payment_methods.delete': D('metodos_pago'),

    'payments.get_all': R('pagos'),
    'payments.get_pending': R('pagos'),
    'payments.get_one': R('pagos'),
    'payments.approve': U('pagos'),
    'payments.reject': U('pagos'),

    'pricing_bp.get_rates': LOGIN,
    'pricing_bp.get_active_rate': LOGIN,
    'pricing_bp.calculate_price': LOGIN,
    'pricing_bp.get_settings': R('tasas_avanzadas'),
    'pricing_bp.save_manual_rate': C('tasas_avanzadas') + U('tasas_avanzadas'),
    'pricing_bp.scrape_rates': C('tasas_avanzadas') + U('tasas_avanzadas'),
    'pricing_bp.update_settings': U('tasas_avanzadas'),

    'products.get_all': LOGIN,
    'products.get_active': PUBLIC,
    'products.get_one': LOGIN,
    'products.get_by_brand': LOGIN,
    'products.get_by_category': LOGIN,
    'products.get_by_sucursal': LOGIN,
    'products.search': LOGIN,
    'products.check_unique': STAFF,
    'products.create': C('productos'),
    'products.update': U('productos'),
    'products.toggle': U('productos') + D('productos'),

    'profile.get_profile': LOGIN,
    'profile.update_profile': LOGIN,
    'profile.update_email': LOGIN,
    'profile.change_password': LOGIN,
    'profile.update_photo': LOGIN,

    'promotions.get_all': R('promociones', 'qr', 'escaner'),
    'promotions.get_active': LOGIN,
    'promotions.get_one': LOGIN,
    'promotions.check_unique': STAFF,
    'promotions.create': C('promociones'),
    'promotions.update': U('promociones'),
    'promotions.upload_image': U('promociones'),
    'promotions.delete': D('promociones'),
    'promotions.assign_card': C('promociones') + U('promociones'),
    'promotions.add_point': U('promociones'),
    'promotions.all_cards': R('promociones'),
    'promotions.client_cards': LOGIN,
    'promotions.my_cards': LOGIN,
    'promotions.card_history': LOGIN,
    'promotions.get_card': LOGIN,

    'purchase_orders.get_all': R('orden_compra'),
    'purchase_orders.stats': R('orden_compra'),
    'purchase_orders.get_one_order': R('orden_compra'),
    'purchase_orders.get_pdf': R('orden_compra'),
    'purchase_orders.create': C('orden_compra'),
    'purchase_orders.mark_as_bought': U('orden_compra'),

    'qr.get_all': R('qr'),
    'qr.create': C('qr'),
    'qr.update': U('qr'),
    'qr.delete': D('qr'),
    'qr.get_one': LOGIN,
    'qr.generate_image': LOGIN,
    'qr.my_qrs': LOGIN,
    'qr.scan': LOGIN,

    'rates.get_rates': PUBLIC,
    'rates.get_bcv_only': PUBLIC,
    'rates.get_binance_only': PUBLIC,

    'reports.dashboard': R('reportes', 'reportes_estadisticos', 'dashboard'),
    'reports.recent_orders': R('reportes', 'reportes_estadisticos', 'dashboard'),
    'reports.query_reports': R('reportes', 'ordenes'),
    'reports.export_reports': R('reportes', 'ordenes'),
    'reports.export_table': STAFF,

    'roles.get_all': R('roles', 'usuarios'),
    'roles.get_one': R('roles'),
    'roles.get_permissions': R('roles'),
    'roles.get_modules': R('roles'),
    'roles.create': C('roles'),
    'roles.update': U('roles'),
    'roles.delete': D('roles'),
    'roles.save_permissions': U('roles'),

    'scanner.scan_qr': LOGIN,
    'scanner.invoice_qr_image': LOGIN,
    'scanner.solicitar_validacion': LOGIN,
    'scanner.scanner_promotions': LOGIN,
    'scanner.get_solicitudes_pendientes': R('pagos'),
    'scanner.responder_validacion': U('pagos'),
    'scanner.alerta_vista': R('pagos'),

    'service_mechanics.get_all': R('servicio_mecanico'),
    'service_mechanics.get_one': R('servicio_mecanico'),
    'service_mechanics.create': C('servicio_mecanico'),
    'service_mechanics.update': U('servicio_mecanico'),
    'service_mechanics.update_mechanic': U('servicio_mecanico'),
    'service_mechanics.update_status': U('servicio_mecanico'),
    'service_mechanics.delete': D('servicio_mecanico'),

    'services.get_all': STAFF,
    'services.get_one': LOGIN,
    'services.get_active': PUBLIC,
    'services.get_by_sucursal': LOGIN,
    'services.check_unique': STAFF,
    'services.create': C('servicios'),
    'services.update': U('servicios'),
    'services.delete': D('servicios'),
    'services.toggle': U('servicios') + D('servicios'),

    'stats.revenue_timeline': R('reportes_estadisticos', 'reportes'),
    'stats.top_products': R('reportes_estadisticos', 'reportes'),
    'stats.order_status': R('reportes_estadisticos', 'reportes'),
    'stats.payment_methods': R('reportes_estadisticos', 'reportes'),
    'stats.top_services': R('reportes_estadisticos', 'reportes'),

    'sucursales.get_all': STAFF,
    'sucursales.get_one': LOGIN,
    'sucursales.get_active': PUBLIC,
    'sucursales.check_unique': STAFF,
    'sucursales.create': C('sucursales'),
    'sucursales.update': U('sucursales'),
    'sucursales.delete': D('sucursales'),
    'sucursales.toggle': U('sucursales') + D('sucursales'),

    'suppliers.get_all': R('proveedores'),
    'suppliers.get_one': R('proveedores', 'orden_compra'),
    'suppliers.get_active': R('proveedores', 'orden_compra'),
    'suppliers.check_unique': STAFF,
    'suppliers.create': C('proveedores'),
    'suppliers.update': U('proveedores'),
    'suppliers.toggle': U('proveedores') + D('proveedores'),

    'tasas.get_all': LOGIN,
    'tasas.get_today': LOGIN,
    'tasas.get_latest': LOGIN,
    'tasas.create': C('tasas_avanzadas'),
    'tasas.update': U('tasas_avanzadas'),
    'tasas.delete': D('tasas_avanzadas'),
    'tasas.sync_scraping': C('tasas_avanzadas') + U('tasas_avanzadas'),

    'ticket_bp.get_all': LOGIN,
    'ticket_bp.get_one': LOGIN,
    'ticket_bp.create': LOGIN,
    'ticket_bp.reply': LOGIN,
    'ticket_bp.update_status': U('tickets'),
    'ticket_bp.stats': R('tickets'),

    'users.get_all': R('usuarios'),
    'users.get_one': R('usuarios'),
    'users.search': R('usuarios'),
    'users.check_unique': STAFF,
    'users.create': C('usuarios'),
    'users.update': U('usuarios'),
    'users.toggle_status': U('usuarios') + D('usuarios'),
    'users.delete': D('usuarios'),

    'vehicle_log_bp.create': LOGIN,
    'vehicle_log_bp.get_one': LOGIN,
    'vehicle_log_bp.get_by_client': LOGIN,
    'vehicle_log_bp.get_by_vehicle': LOGIN,
    'vehicle_log_bp.oil_changes': LOGIN,
    'vehicle_log_bp.predictions_by_client': LOGIN,
    'vehicle_log_bp.admin_listing': R('bitacora_vehiculo'),
    'vehicle_log_bp.predictions': R('bitacora_vehiculo'),
    'vehicle_log_bp.attend_prediction': U('bitacora_vehiculo'),
    'vehicle_log_bp.run_cycle': C('bitacora_vehiculo') + U('bitacora_vehiculo'),

    'vehicle_bp.get_all': LOGIN,
    'vehicle_bp.get_one': LOGIN,
    'vehicle_bp.create': LOGIN,
    'vehicle_bp.update': LOGIN,
    'vehicle_bp.update_km': LOGIN,
    'vehicle_bp.delete': LOGIN,
    'vehicle_bp.upload_carnet': LOGIN,
    'vehicle_bp.get_cauchos': LOGIN,
    'vehicle_bp.add_caucho': LOGIN,
    'vehicle_bp.scan_title': LOGIN,
    'vehicle_bp.update_caucho': STAFF,
    'vehicle_bp.delete_caucho': STAFF,
}

FORBIDDEN_MESSAGE = "No autorizado"


def rule_for(endpoint):
    return ACCESS.get(endpoint, LOGIN)


def _forbidden():
    return jsonify({"status": "error", "message": FORBIDDEN_MESSAGE}), 403


def authorize(endpoint):
    if not endpoint:
        return None
    rule = rule_for(endpoint)
    if rule in (PUBLIC, LOGIN):
        return None
    if not (is_employee() or is_admin()):
        return _forbidden()
    if rule == STAFF:
        return None
    if has_any_permission(*rule):
        return None
    return _forbidden()

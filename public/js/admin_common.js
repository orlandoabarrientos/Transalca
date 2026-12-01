
function escapeHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function normalizeSystemMessage(message) {
    const text = String(message || '').trim();
    if (!text) return 'Operacion procesada.';
    const lower = text.charAt(0).toUpperCase() + text.slice(1);
    return lower.endsWith('.') || lower.endsWith('?') || lower.endsWith('!') ? lower : `${lower}.`;
}

function splitDocumentValue(value, defaultPrefix = 'V') {
    const raw = String(value || '').toUpperCase().replace(/\./g, '').trim();
    const compact = raw.replace(/[^A-Z0-9]/g, '');
    if (!compact) return { prefix: defaultPrefix, number: '' };
    if (/^[A-Z]/.test(compact)) {
        return { prefix: compact[0], number: compact.slice(1) };
    }
    return { prefix: defaultPrefix, number: compact.replace(/\D/g, '') };
}

function splitRifValue(value, defaultPrefix = 'J') {
    const doc = splitDocumentValue(value, defaultPrefix);
    return { prefix: doc.prefix, number: doc.number.replace(/\D/g, '').slice(0, 9) };
}

function setDocumentFields(prefixId, numberId, value, defaultPrefix = 'V') {
    const doc = splitDocumentValue(value, defaultPrefix);
    const prefix = document.getElementById(prefixId);
    const number = document.getElementById(numberId);
    if (prefix) prefix.value = doc.prefix || defaultPrefix;
    if (number) number.value = doc.number || '';
}

function setRifFields(prefixId, numberId, value, defaultPrefix = 'J') {
    const doc = splitRifValue(value, defaultPrefix);
    const prefix = document.getElementById(prefixId);
    const number = document.getElementById(numberId);
    if (prefix) prefix.value = doc.prefix || defaultPrefix;
    if (number) number.value = doc.number || '';
}

function buildDocumentValue(prefixId, numberId) {
    const prefix = (document.getElementById(prefixId)?.value || '').trim().toUpperCase();
    const number = (document.getElementById(numberId)?.value || '').replace(/\D/g, '');
    return prefix && number ? `${prefix}-${number}` : '';
}

function buildRifValue(prefixId, numberId) {
    const prefix = (document.getElementById(prefixId)?.value || '').trim().toUpperCase();
    const number = (document.getElementById(numberId)?.value || '').replace(/\D/g, '');
    return prefix && number.length === 9 ? `${prefix}-${number.slice(0, 8)}-${number.slice(8)}` : '';
}

var PHONE_PREFIXES = ['0412', '0414', '0416', '0422', '0424', '0426'];

function splitPhoneValue(value, defaultPrefix = '0412') {
    let digits = String(value || '').replace(/\D/g, '');
    if (!digits) return { prefix: defaultPrefix, number: '' };
    if (digits.length === 12 && digits.startsWith('58')) {
        digits = '0' + digits.slice(2);
    } else if (digits.length === 10 && digits.startsWith('4')) {
        digits = '0' + digits;
    }
    if (digits.length > 7) {
        const candidate = digits.slice(0, 4);
        if (PHONE_PREFIXES.includes(candidate)) {
            return { prefix: candidate, number: digits.slice(4, 11) };
        }
        if (digits.startsWith('04')) {
            return { prefix: defaultPrefix, number: digits.slice(4, 11) };
        }
    }
    return { prefix: defaultPrefix, number: digits.slice(0, 7) };
}

function setPhoneFields(prefixId, numberId, value, defaultPrefix = '0412') {
    const phone = splitPhoneValue(value, defaultPrefix);
    const prefix = document.getElementById(prefixId);
    const number = document.getElementById(numberId);
    if (prefix) prefix.value = PHONE_PREFIXES.includes(phone.prefix) ? phone.prefix : defaultPrefix;
    if (number) number.value = phone.number || '';
}

function buildPhoneValue(prefixId, numberId) {
    const prefix = (document.getElementById(prefixId)?.value || '').trim();
    const number = (document.getElementById(numberId)?.value || '').replace(/\D/g, '');
    if (!number) return '';
    return PHONE_PREFIXES.includes(prefix) ? `${prefix}${number}` : '';
}

function cssEscapeValue(value) {
    if (typeof CSS !== 'undefined' && CSS.escape) return CSS.escape(String(value));
    return String(value).replace(/["\\]/g, '\\$&');
}

function getFieldFeedback(el) {
    if (!el) return null;
    const inputGroup = el.closest('.input-group');
    if (inputGroup) {
        if (inputGroup.classList.contains('auth-password-group') || inputGroup.querySelector('.auth-password-toggle')) {
            const insideFb = inputGroup.querySelector('.invalid-feedback');
            if (insideFb) insideFb.remove();
        }
        let feedback = inputGroup.nextElementSibling;
        while (feedback && !feedback.classList.contains('invalid-feedback')) {
            feedback = feedback.nextElementSibling;
        }
        if (!feedback && inputGroup.parentNode) {
            feedback = inputGroup.parentNode.querySelector(':scope > .invalid-feedback') || inputGroup.parentNode.querySelector('.invalid-feedback');
        }
        if (!feedback && inputGroup.parentNode) {
            feedback = document.createElement('div');
            feedback.className = 'invalid-feedback';
            inputGroup.insertAdjacentElement('afterend', feedback);
        }
        return feedback;
    }
    let feedback = el.nextElementSibling;
    while (feedback && !feedback.classList.contains('invalid-feedback')) {
        feedback = feedback.nextElementSibling;
    }
    if (!feedback && el.parentNode) {
        feedback = el.parentNode.querySelector(':scope > .invalid-feedback') || el.parentNode.querySelector('.invalid-feedback');
    }
    if (!feedback && el.parentNode) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        el.parentNode.appendChild(feedback);
    }
    return feedback;
}

function setFieldError(el, message) {
    if (!el) return;
    el.classList.add('is-invalid');
    el.classList.remove('is-valid');
    const feedback = getFieldFeedback(el);
    if (feedback) {
        feedback.textContent = message || '';
        feedback.style.display = 'block';
        const msg = (message || '').toLowerCase();
        if (msg.includes('ya existe') || msg.includes('ya registrado') || msg.includes('ya esta registrado') || msg.includes('ya está registrado') || msg.includes('ya registrada') || msg.includes('ya esta registrada') || msg.includes('ya está registrada') || msg.includes('ya se encuentra')) {
            feedback.style.color = '#dc3545';
        } else {
            feedback.style.color = '#b0b0b0';
        }
    }
    syncSelect2ValidationState(el);
}

function clearFieldError(el) {
    if (!el) return;
    el.classList.remove('is-invalid');
    const inputGroup = el.closest('.input-group');
    if (inputGroup && inputGroup.querySelector('.is-invalid')) {
        syncSelect2ValidationState(el);
        return;
    }
    const feedback = getFieldFeedback(el);
    if (feedback) {
        feedback.textContent = '';
        feedback.style.display = 'none';
        feedback.style.color = '';
    }
    syncSelect2ValidationState(el);
}

function syncSelect2ValidationState(el) {
    if (!el || el.tagName !== 'SELECT') return;
    const container = el.nextElementSibling;
    if (!container || !container.classList.contains('select2')) return;
    const selection = container.querySelector('.select2-selection');
    if (!selection) return;
    selection.classList.toggle('is-invalid', el.classList.contains('is-invalid'));
    selection.classList.toggle('is-valid', el.classList.contains('is-valid'));
}

const SELECT_TAMPER_MESSAGE = 'El valor seleccionado no es válido o fue modificado. Recargue la página e intente nuevamente.';

function selectAllowedValues(select) {
    return Array.from(select.options || []).map(opt => opt.value);
}

function isSelectRequired(formId, select) {
    if (select.required || select.dataset.required === 'true') return true;
    const rule = formId && Validator.rules[formId] ? Validator.rules[formId][select.id] : null;
    return !!(rule && rule.required);
}

function validateSelectIntegrity(formId, select) {
    if (!select || select.tagName !== 'SELECT' || select.disabled) {
        if (select) clearFieldError(select);
        return true;
    }
    if (select.dataset.externalError) {
        setFieldError(select, select.dataset.externalError);
        return false;
    }
    const rule = formId && Validator.rules[formId] ? Validator.rules[formId][select.id] : null;
    const required = isSelectRequired(formId, select);
    const allowed = selectAllowedValues(select);
    if (select.multiple) {
        const selected = Array.from(select.selectedOptions).map(opt => opt.value).filter(val => val !== '');
        if (selected.length === 0) {
            if (required) { setFieldError(select, (rule && rule.requiredMsg) || 'Debe seleccionar al menos una opción.'); return false; }
            clearFieldError(select); select.classList.remove('is-valid'); return true;
        }
        if (selected.some(val => !allowed.includes(val))) { setFieldError(select, SELECT_TAMPER_MESSAGE); return false; }
        select.classList.add('is-valid'); clearFieldError(select); return true;
    }
    const value = (select.value || '').trim();
    if (!value) {
        if (required) { setFieldError(select, (rule && rule.requiredMsg) || 'Debe seleccionar una opción.'); return false; }
        clearFieldError(select); select.classList.remove('is-valid'); return true;
    }
    if (!allowed.includes(value)) { setFieldError(select, SELECT_TAMPER_MESSAGE); return false; }
    if (rule && typeof rule.custom === 'function' && !rule.custom(value)) {
        setFieldError(select, rule.customMsg || SELECT_TAMPER_MESSAGE);
        return false;
    }
    select.classList.add('is-valid'); clearFieldError(select); return true;
}

const ADMIN_SIDEBAR_CACHE_KEY = 'transalca_admin_sidebar_cache_v2';
const ADMIN_SESSION_CACHE_KEY = 'transalca_admin_session_cache_v2';
const ADMIN_MANT_EXPANDED_KEY = 'transalca_admin_mant_expanded_v1';
const ADMIN_NOTIF_CACHE_KEY = 'transalca_admin_notif_cache_v1';

if (typeof window !== 'undefined' && window.location.pathname.startsWith('/auth/')) {
    try {
        sessionStorage.removeItem(ADMIN_SIDEBAR_CACHE_KEY);
        sessionStorage.removeItem(ADMIN_SESSION_CACHE_KEY);
        sessionStorage.removeItem(ADMIN_NOTIF_CACHE_KEY);
        sessionStorage.removeItem('transalca_client_session_cache_v1');
    } catch (e) { }
}

let sidebarRenderInFlight = false;
let sidebarScrollRestoring = false;
let adminSessionCache = (() => {
    try {
        return JSON.parse(sessionStorage.getItem(ADMIN_SESSION_CACHE_KEY) || 'null');
    } catch (e) {
        return null;
    }
})();

const DEFAULT_SIDEBAR_MODS = [
    { nombre: 'dashboard', titulo: 'Dashboard', ruta: '/admin/dashboard', icono: 'bi bi-grid-1x2-fill' },
    { nombre: 'categorias', titulo: 'G. Categorías', ruta: '/admin/categories', icono: 'bi bi-tags-fill' },
    { nombre: 'clientes', titulo: 'G. Clientes', ruta: '/admin/clients', icono: 'bi bi-people-fill' },
    { nombre: 'qr', titulo: 'G. Códigos QR', ruta: '/admin/qr', icono: 'bi bi-qr-code' },
    { nombre: 'credito', titulo: 'G. Crédito', ruta: '/admin/credit', icono: 'bi bi-receipt-cutoff' },
    { nombre: 'empresas', titulo: 'G. Empresa', ruta: '/admin/companies', icono: 'bi bi-buildings-fill' },
    { nombre: 'escaner', titulo: 'G. Escáner QR', ruta: '/scanner', icono: 'bi bi-upc-scan' },
    { nombre: 'marcas', titulo: 'G. Marcas', ruta: '/admin/brands', icono: 'bi bi-award-fill' },
    { nombre: 'mecanicos', titulo: 'G. Mecánicos', ruta: '/admin/mechanics', icono: 'bi bi-person-badge-fill' },
    { nombre: 'metodos_pago', titulo: 'G. Métodos de Pago', ruta: '/admin/payment_methods', icono: 'bi bi-wallet2' },
    { nombre: 'perfil', titulo: 'G. Mi Perfil', ruta: '/admin/profile', icono: 'bi bi-person-circle' },
    { nombre: 'modulos', titulo: 'G. Módulos', ruta: '/admin/modulos', icono: 'bi bi-grid-3x3-gap-fill' },
    { nombre: 'ordenes_compra', titulo: 'G. Orden de Compra', ruta: '/admin/purchase_orders', icono: 'bi bi-cart-dash-fill' },
    { nombre: 'pagos', titulo: 'G. Pagos', ruta: '/admin/payments', icono: 'bi bi-credit-card-2-front-fill' },
    { nombre: 'productos', titulo: 'G. Productos', ruta: '/admin/products', icono: 'bi bi-box-seam-fill' },
    { nombre: 'promociones', titulo: 'G. Promociones', ruta: '/admin/promotions', icono: 'bi bi-gift-fill' },
    { nombre: 'proveedores', titulo: 'G. Proveedores', ruta: '/admin/suppliers', icono: 'bi bi-truck' },
    { nombre: 'respaldos', titulo: 'G. Respaldos', ruta: '/admin/backup', icono: 'bi bi-database-fill-down' },
    { nombre: 'roles', titulo: 'G. Roles', ruta: '/admin/roles', icono: 'bi bi-shield-lock-fill' },
    { nombre: 'servicio_mecanico', titulo: 'G. Servicio Mecánico', ruta: '/admin/service_mechanics', icono: 'bi bi-tools' },
    { nombre: 'servicios', titulo: 'G. Servicios', ruta: '/admin/services', icono: 'bi bi-wrench-adjustable' },
    { nombre: 'sucursales', titulo: 'G. Sucursales', ruta: '/admin/sucursales', icono: 'bi bi-building' },
    { nombre: 'tasas', titulo: 'G. Tasa de Cambio', ruta: '/admin/tasas', icono: 'bi bi-currency-dollar' },
    { nombre: 'tickets', titulo: 'G. Tickets Soporte', ruta: '/admin/tickets', icono: 'bi bi-chat-dots-fill' },
    { nombre: 'usuarios', titulo: 'G. Usuarios', ruta: '/admin/users', icono: 'bi bi-people-fill' },
    { nombre: 'guia', titulo: 'Guía', ruta: '/admin/guide', icono: 'bi bi-journal-bookmark-fill' },
    { nombre: 'bitacora', titulo: 'L. Bitácora', ruta: '/admin/bitacora', icono: 'bi bi-journal-text' },
    { nombre: 'bitacora_vehiculo', titulo: 'R. Bitacora Vehiculo', ruta: '/admin/vehicle_log', icono: 'bi bi-car-front-fill' },
    { nombre: 'ordenes_venta', titulo: 'R. Orden de Venta', ruta: '/admin/orders_sales', icono: 'bi bi-cart-check-fill' },
    { nombre: 'inventario', titulo: 'R. Stock', ruta: '/admin/inventory', icono: 'bi bi-archive-fill' },
    { nombre: 'reportes', titulo: 'Reportes', ruta: '/admin/reports', icono: 'bi bi-file-earmark-spreadsheet-fill' },
    { nombre: 'reportes_estadisticos', titulo: 'Reportes Estadísticos', ruta: '/admin/report_stats', icono: 'bi bi-pie-chart-fill' }
];

async function getAdminSessionForPermissions(force = false) {
    if (!force && adminSessionCache && adminSessionCache._ts && (Date.now() - adminSessionCache._ts < 120000)) {
        return adminSessionCache;
    }
    const res = await apiCall('/auth/session');
    if (res && res.status === 'success' && res.user) {
        adminSessionCache = { ...res.user, _ts: Date.now() };
    } else {
        adminSessionCache = null;
    }
    try {
        if (adminSessionCache) {
            sessionStorage.setItem(ADMIN_SESSION_CACHE_KEY, JSON.stringify(adminSessionCache));
        } else {
            sessionStorage.removeItem(ADMIN_SESSION_CACHE_KEY);
        }
    } catch (e) { }
    return adminSessionCache;
}

function hasBackupPermission(user, action) {
    if (!user) return true;
    if ((user.roles || []).includes('Administrador')) return true;
    return Boolean((user.permisos || {}).respaldos?.[action]);
}

function isMaintenanceExpanded() {
    try {
        const val = sessionStorage.getItem(ADMIN_MANT_EXPANDED_KEY);
        return val === null ? true : val === '1';
    } catch (e) {
        return true;
    }
}

function maintenanceSidebarHtml(user) {
    const canCreateBackup = hasBackupPermission(user, 'crear');
    const canRestoreBackup = hasBackupPermission(user, 'actualizar');
    if (!canCreateBackup && !canRestoreBackup) return '';
    const expanded = isMaintenanceExpanded();
    let html = `<a href="#" class="nav-link${expanded ? '' : ' collapsed'}" data-bs-toggle="collapse" data-bs-target="#mantSubmenu" aria-expanded="${expanded ? 'true' : 'false'}"><i class="bi bi-tools"></i> Mantenimiento<i class="bi bi-chevron-down mant-chevron"></i></a>`;
    html += `<div class="collapse${expanded ? ' show' : ''}" id="mantSubmenu">`;
    if (canCreateBackup) {
        html += '<a href="#" class="nav-link mant-sub" onclick="sidebarCrearRespaldo(event)"><i class="bi bi-database-fill-add"></i> Crear respaldo</a>';
    }
    if (canRestoreBackup) {
        html += '<a href="#" class="nav-link mant-sub" onclick="sidebarRestaurarUltimoRespaldo(event)"><i class="bi bi-database-fill-up"></i> Restaurar último respaldo</a>';
    }
    html += '</div>';
    return html;
}

function getSidebarSortKey(titulo) {
    return (titulo || '')
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase()
        .trim();
}

function sortSidebarModules(mods) {
    const list = Array.isArray(mods) ? [...mods] : [];
    const dashboardMod = list.find(m => (m.nombre || '').toLowerCase() === 'dashboard' || (m.ruta || '').endsWith('/dashboard'));
    const otherMods = list.filter(m => m !== dashboardMod);
    otherMods.sort((a, b) => {
        const ta = getSidebarSortKey(a.titulo || a.nombre);
        const tb = getSidebarSortKey(b.titulo || b.nombre);
        return ta.localeCompare(tb, 'es', { sensitivity: 'base' });
    });
    return { dashboardMod, otherMods };
}

function computeSidebarSignature(mods, user) {
    const { dashboardMod, otherMods } = sortSidebarModules(mods);
    const ordered = [...(dashboardMod ? [dashboardMod] : []), ...otherMods].map(m => ({
        r: m.ruta || '',
        t: m.titulo || m.nombre || '',
        i: m.icono || ''
    }));
    return JSON.stringify({
        u: user ? user.id : null,
        c: hasBackupPermission(user, 'crear'),
        u2: hasBackupPermission(user, 'actualizar'),
        m: ordered
    });
}

function buildSidebarInnerHtml(mods, user) {
    const { dashboardMod, otherMods } = sortSidebarModules(mods);
    const maintenanceHtml = maintenanceSidebarHtml(user);
    const currentPath = window.location.pathname;
    const currentPage = currentPath.split('/').pop();

    const mobileHeaderHtml = `
<div class="sidebar-mobile-header d-flex align-items-center justify-content-between px-3 py-2 border-bottom d-md-none" style="border-color:rgba(255,255,255,0.08)!important;min-height:50px;">
    <span class="fw-bold text-white d-flex align-items-center gap-2" style="font-size:0.95rem;">
        <i class="bi bi-layout-sidebar-inset text-warning"></i> Menú
    </span>
    <button type="button" class="btn btn-sm text-white-50 p-1 btn-close-sidebar" id="closeSidebar" aria-label="Cerrar menú">
        <i class="bi bi-x-lg fs-5 text-white"></i>
    </button>
</div>`;

    let html = mobileHeaderHtml;
    if (dashboardMod) {
        const page = (dashboardMod.ruta || '').split('/').pop();
        const isActive = dashboardMod.ruta === currentPath || page === currentPage;
        html += `<a href="${escapeHtml(dashboardMod.ruta)}" class="nav-link${isActive ? ' active' : ''}" data-page="${escapeHtml(page)}"><i class="${escapeHtml(dashboardMod.icono || 'bi bi-grid-1x2-fill')}"></i> ${escapeHtml(dashboardMod.titulo)}</a>`;
    }

    let maintenanceInserted = false;
    otherMods.forEach(m => {
        const sortKey = getSidebarSortKey(m.titulo || m.nombre);
        if (!maintenanceInserted && maintenanceHtml && sortKey.localeCompare('mantenimiento', 'es', { sensitivity: 'base' }) > 0) {
            html += maintenanceHtml;
            maintenanceInserted = true;
        }
        const page = (m.ruta || '').split('/').pop();
        const isActive = m.ruta === currentPath || (m.ruta && m.ruta.startsWith('/admin/') && page === currentPage);
        html += `<a href="${escapeHtml(m.ruta)}" class="nav-link${isActive ? ' active' : ''}" data-page="${escapeHtml(page)}"><i class="${escapeHtml(m.icono || 'bi bi-app')}"></i> ${escapeHtml(m.titulo)}</a>`;
    });
    if (maintenanceHtml && !maintenanceInserted) {
        html += maintenanceHtml;
    }
    html += '<hr style="border-color:rgba(255,255,255,0.1);margin:8px 16px;">';
    html += '<a href="/client/home" class="nav-link" style="color:#22c55e;"><i class="bi bi-shop"></i> Ver Tienda</a>';
    html += '<a href="#" class="nav-link" id="btnLogout"><i class="bi bi-box-arrow-left"></i> Cerrar Sesión</a>';
    return html;
}

function markActiveSidebarLink(sidebar) {
    if (!sidebar) return;
    const path = window.location.pathname;
    const page = path.split('/').pop();
    sidebar.querySelectorAll('a.nav-link[href]').forEach(link => {
        const href = link.getAttribute('href');
        if (!href || href === '#') return;
        const isMatch = href === path || (path.startsWith('/admin/') && link.dataset.page === page);
        link.classList.toggle('active', isMatch);
    });
}

function restoreSidebarScrollSync(sidebar) {
    if (!sidebar) return;
    try {
        const scrollTop = sessionStorage.getItem('adminSidebarScrollTop');
        if (scrollTop !== null) {
            const parsed = parseInt(scrollTop, 10);
            if (Number.isFinite(parsed)) {
                sidebarScrollRestoring = true;
                sidebar.scrollTop = parsed;
                requestAnimationFrame(() => {
                    sidebar.scrollTop = parsed;
                    sidebarScrollRestoring = false;
                });
            }
        }
    } catch (e) {
        sidebarScrollRestoring = false;
    }
}

function bindSidebarEvents(sidebar) {
    if (!sidebar) return;
    bindReliableSidebarNavigation();
    if (sidebar.dataset.sidebarEventsBound !== '1') {
        sidebar.dataset.sidebarEventsBound = '1';
        sidebar.addEventListener('scroll', () => {
            if (sidebarScrollRestoring || sidebarRenderInFlight) return;
            try {
                sessionStorage.setItem('adminSidebarScrollTop', String(sidebar.scrollTop));
            } catch (e) { }
        }, { passive: true });

        sidebar.addEventListener('show.bs.collapse', (e) => {
            if (e.target && e.target.id === 'mantSubmenu') {
                try { sessionStorage.setItem(ADMIN_MANT_EXPANDED_KEY, '1'); } catch (err) { }
            }
        });
        sidebar.addEventListener('hide.bs.collapse', (e) => {
            if (e.target && e.target.id === 'mantSubmenu') {
                try { sessionStorage.setItem(ADMIN_MANT_EXPANDED_KEY, '0'); } catch (err) { }
            }
        });
    }
}

function hydrateAdminSidebarSync() {
    const container = document.getElementById('sidebarContainer');
    if (!container) return null;
    let sidebar = document.getElementById('adminSidebar');
    if (sidebar) {
        markActiveSidebarLink(sidebar);
        bindSidebarEvents(sidebar);
        return sidebar;
    }

    let cached = null;
    try {
        cached = JSON.parse(sessionStorage.getItem(ADMIN_SIDEBAR_CACHE_KEY) || 'null');
    } catch (e) { }

    const mods = (cached && Array.isArray(cached.mods) && cached.mods.length) ? cached.mods : DEFAULT_SIDEBAR_MODS;
    const user = (cached && cached.user) ? cached.user : adminSessionCache;
    const innerHtml = buildSidebarInnerHtml(mods, user);

    container.innerHTML = `<div class="sidebar sidebar-no-transition" id="adminSidebar">${innerHtml}</div>`;
    sidebar = document.getElementById('adminSidebar');
    if (sidebar) {
        if (cached && cached.signature) {
            sidebar.dataset.dynamicReady = '1';
            sidebar.dataset.sidebarSignature = cached.signature;
            if (cached.ts && (Date.now() - cached.ts < 120000)) {
                sidebar.dataset.dynamicVerified = '1';
            }
        }
        sidebar.dataset.scrollRestored = '1';
        bindSidebarEvents(sidebar);
        restoreSidebarScrollSync(sidebar);
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                sidebar.classList.remove('sidebar-no-transition');
            });
        });
    }
    return sidebar;
}

function buildAdminNavbarHtml() {
    const user = adminSessionCache;
    const fullName = user ? `${escapeHtml(user.nombre || '')} ${escapeHtml(user.apellido || '')}`.trim() : '';
    const photo = user && user.foto ? `/public/assets/profile_pics/${escapeHtml(user.foto)}` : '/public/assets/profile_pics/default.png';
    let cachedBcv = '--';
    try {
        const ratesCache = JSON.parse(localStorage.getItem('transalca_rates_cache_v1') || 'null');
        const bcvVal = parseFloat(ratesCache?.data?.bcv || 0);
        if (bcvVal > 0) cachedBcv = bcvVal.toFixed(2);
    } catch (e) { }
    const currency = (localStorage.getItem('transalca_currency') || 'USD').toUpperCase() === 'VES' ? 'VES' : 'USD';
    const toggleLabel = currency === 'USD' ? 'Ver precios en bolívares' : 'Ver precios en dólares';

    return `<nav class="top-navbar">
    <div class="d-flex align-items-center gap-3">
        <button type="button" class="btn d-md-none" id="toggleSidebar" aria-label="Abrir menú" title="Abrir menú lateral"><i class="bi bi-list fs-3"></i></button>
        <h5 class="page-title mb-0 fw-bold" style="color:var(--text-dark); letter-spacing:0.5px;">
            TRANSALCA <span class="fw-normal text-muted fs-6 d-none d-sm-inline">| Sistema de Gestión</span>
        </h5>
        <span id="pageTitle" style="display:none;"></span>
    </div>
    <div class="d-flex align-items-center gap-3">
        <div class="d-none d-lg-flex align-items-center gap-2" id="adminRatesBar" style="font-size:0.68rem;font-weight:600;">
            <span style="background:var(--primary-soft);padding:3px 10px;border-radius:12px;color:var(--primary-dark);">
                <i class="bi bi-bank me-1"></i>BCV: <span id="rateBcvAdmin">${cachedBcv}</span> Bs
            </span>
        </div>
        <div class="dropdown">
            <button class="btn btn-sm position-relative" data-bs-toggle="dropdown" id="bellBtn" title="Notificaciones">
                <i class="bi bi-bell-fill" style="font-size:1.15rem;color:var(--text-secondary);"></i>
                <span class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger" id="notifBadge" style="display:none;font-size:0.6rem;">0</span>
            </button>
            <div class="dropdown-menu dropdown-menu-end p-0" style="width:340px;max-height:380px;overflow-y:auto;" id="notifDropdown">
                <div class="d-flex justify-content-between align-items-center px-3 py-2 border-bottom" style="background:var(--bg-card);">
                    <strong style="font-size:0.85rem;">Notificaciones</strong>
                    <button class="btn btn-sm btn-link text-decoration-none p-0" data-admin-notifications-read-all style="font-size:0.75rem;">Marcar todas</button>
                </div>
                <div id="notifList"><div class="text-center text-muted py-3" style="font-size:0.8rem;">Sin notificaciones</div></div>
            </div>
        </div>
        <a href="/client/home" class="btn btn-sm btn-outline-success" title="Ver Tienda"><i class="bi bi-shop me-1"></i>Ver Tienda</a>
        <div class="user-info">
            <span class="d-none d-md-inline" id="navUserName">${fullName}</span>
            <img src="${photo}" alt="Perfil" id="navUserPhoto">
            <div class="dropdown">
                <button class="btn btn-sm" data-bs-toggle="dropdown"><i class="bi bi-chevron-down"></i></button>
                <ul class="dropdown-menu dropdown-menu-end">
                    <li><a class="dropdown-item" href="/admin/profile"><i class="bi bi-person-circle me-2"></i>Mi Perfil</a></li>
                    <li><a class="dropdown-item" href="#" data-currency-toggle><i class="bi bi-currency-exchange me-2"></i><span data-currency-toggle-label>${toggleLabel}</span></a></li>
                    <li><hr class="dropdown-divider"></li>
                    <li><a class="dropdown-item" href="#" id="navLogout"><i class="bi bi-box-arrow-left me-2"></i>Cerrar Sesión</a></li>
                </ul>
            </div>
        </div>
    </div>
</nav>`;
}

function hydrateAdminNavbarSync() {
    const container = document.getElementById('navbarContainer');
    if (!container || document.body.classList.contains('client-store')) return null;
    if (!container.querySelector('.top-navbar')) {
        container.innerHTML = buildAdminNavbarHtml();
    }
    return container.querySelector('.top-navbar');
}

function hydrateAdminLayoutSync() {
    if (!document.getElementById('sidebarContainer')) return;
    hydrateAdminSidebarSync();
    hydrateAdminNavbarSync();
}

function installAdminComponentLoadInterceptor() {
    if (!window.jQuery || !window.jQuery.fn || window.jQuery.fn.__transalcaAdminLoadWrapped) return;
    const origLoad = window.jQuery.fn.load;
    window.jQuery.fn.load = function (url, params, callback) {
        const cb = typeof params === 'function' ? params : callback;
        if (typeof url === 'string') {
            if (url.includes('admin_sidebar.html')) {
                const sidebar = hydrateAdminSidebarSync();
                if (sidebar) {
                    markActiveSidebarLink(sidebar);
                    restoreSidebarScrollSync(sidebar);
                }
                if (typeof cb === 'function') {
                    this.each(function () { cb.call(this, '', 'success', null); });
                }
                return this;
            }
            if (url.includes('admin_navbar.html')) {
                hydrateAdminNavbarSync();
                initAdminNavbar();
                if (typeof cb === 'function') {
                    this.each(function () { cb.call(this, '', 'success', null); });
                }
                return this;
            }
        }
        return origLoad.apply(this, arguments);
    };
    window.jQuery.fn.__transalcaAdminLoadWrapped = true;
}

installAdminComponentLoadInterceptor();
hydrateAdminLayoutSync();

async function renderDynamicSidebar(force = false) {
    const sidebar = document.getElementById('adminSidebar');
    if (!sidebar || sidebarRenderInFlight) return;
    if (!force && sidebar.dataset.dynamicVerified === '1') return;
    sidebarRenderInFlight = true;
    try {
        const [res, user] = await Promise.all([
            apiCall('/api/modulos/sidebar'),
            getAdminSessionForPermissions(force)
        ]);
        const mods = (res && res.data) || [];
        const maintenanceHtml = maintenanceSidebarHtml(user);
        if (!mods.length && !maintenanceHtml) {
            sidebarRenderInFlight = false;
            return;
        }

        const signature = computeSidebarSignature(mods, user);
        try {
            sessionStorage.setItem(ADMIN_SIDEBAR_CACHE_KEY, JSON.stringify({ mods, user, signature, ts: Date.now() }));
        } catch (e) { }

        sidebar.dataset.dynamicReady = '1';
        sidebar.dataset.dynamicVerified = '1';

        if (!force && sidebar.dataset.sidebarSignature === signature) {
            markActiveSidebarLink(sidebar);
            bindSidebarEvents(sidebar);
            sidebarRenderInFlight = false;
            return;
        }

        const savedScroll = sidebar.scrollTop || parseInt(sessionStorage.getItem('adminSidebarScrollTop') || '0', 10) || 0;
        sidebarScrollRestoring = true;
        sidebar.classList.add('sidebar-no-transition');
        sidebar.innerHTML = buildSidebarInnerHtml(mods, user);
        sidebar.dataset.sidebarSignature = signature;
        markActiveSidebarLink(sidebar);
        bindSidebarEvents(sidebar);
        sidebar.scrollTop = savedScroll;
        requestAnimationFrame(() => {
            sidebar.scrollTop = savedScroll;
            sidebarScrollRestoring = false;
            requestAnimationFrame(() => {
                sidebar.classList.remove('sidebar-no-transition');
            });
        });
    } catch (e) {
        sidebarScrollRestoring = false;
    }
    sidebarRenderInFlight = false;
}

function setupImageRemovers(root = document) {
    const scope = root instanceof Element ? root : document;
    scope.querySelectorAll('input[type="file"]').forEach(input => {
        const accept = (input.getAttribute('accept') || '').toLowerCase();
        if (!accept.includes('image')) return;
        if (input.dataset.removerBound === '1') return;
        if (input.classList.contains('d-none') || (input.style && input.style.display === 'none')) return;
        const container = input.closest('.mb-3, .form-group') || input.parentElement;
        if (!container) return;
        input.dataset.removerBound = '1';
        let preview = container.querySelector('img');
        if (!preview) {
            preview = document.createElement('img');
            preview.alt = 'Vista previa';
            preview.style.display = 'none';
            container.appendChild(preview);
        }
        let wrap = preview.closest('.image-preview-wrap');
        if (!wrap) {
            wrap = document.createElement('span');
            wrap.className = 'image-preview-wrap';
            preview.parentNode.insertBefore(wrap, preview);
            wrap.appendChild(preview);
        }
        let btn = wrap.querySelector('.image-preview-remove');
        if (!btn) {
            btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'image-preview-remove';
            btn.setAttribute('aria-label', 'Quitar imagen');
            btn.innerHTML = '<i class="bi bi-x"></i>';
            wrap.appendChild(btn);
        }
        const form = input.closest('form');
        const removeFlagName = (input.name || input.id || 'imagen') + '_remove';
        const syncVisibility = () => {
            const hasSrc = !!preview.getAttribute('src');
            const shown = getComputedStyle(preview).display !== 'none';
            wrap.style.display = (hasSrc && shown) ? 'inline-block' : 'none';
        };
        btn.addEventListener('click', () => {
            input.value = '';
            preview.removeAttribute('src');
            preview.style.display = 'none';
            wrap.style.display = 'none';
            if (form) {
                let flag = form.querySelector(`input[name="${removeFlagName}"]`);
                if (!flag) {
                    flag = document.createElement('input');
                    flag.type = 'hidden';
                    flag.name = removeFlagName;
                    form.appendChild(flag);
                }
                flag.value = '1';
            }
        });
        input.addEventListener('change', () => {
            if (form) {
                const flag = form.querySelector(`input[name="${removeFlagName}"]`);
                if (flag) flag.value = '';
            }
            const file = input.files && input.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = event => { preview.src = event.target.result; preview.style.display = ''; syncVisibility(); };
                reader.readAsDataURL(file);
            }
        });
        new MutationObserver(syncVisibility).observe(preview, { attributes: true, attributeFilter: ['src', 'style'] });
        syncVisibility();
    });
}

function bindGlobalSelectGuards() {
    if (document.body.dataset.selectGuardsBound === '1') return;
    document.body.dataset.selectGuardsBound = '1';
    document.addEventListener('change', event => {
        const select = event.target && event.target.closest ? event.target.closest('select') : null;
        if (!select) return;
        const form = select.closest('form');
        if (!form) return;
        validateSelectIntegrity(form.id, select);
        if (form.id) updateFormSubmitState(form.id);
    });
}

function showToast(message, type = 'success') {
    let container = document.getElementById('toastContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `toast-custom ${type}`;
    const icons = { success: 'bi-check-circle-fill', error: 'bi-x-circle-fill', warning: 'bi-exclamation-triangle-fill', info: 'bi-info-circle-fill' };
    const colors = { success: 'var(--success)', error: 'var(--danger)', warning: 'var(--warning)', info: 'var(--info)' };
    toast.innerHTML = `<i class="bi ${icons[type] || icons.info}" style="color:${colors[type]};font-size:1.3rem;"></i><span style="flex:1;font-weight:500;font-size:0.85rem;">${escapeHtml(normalizeSystemMessage(message))}</span><button type="button" class="toast-close close-toast" aria-label="Cerrar"><i class="bi bi-x"></i></button>`;
    toast.querySelector('.toast-close')?.addEventListener('click', event => {
        event.preventDefault();
        event.stopPropagation();
        dismissToast(toast);
    });
    container.appendChild(toast);
    setTimeout(() => dismissToast(toast), 5000);
}

function dismissToast(toast) {
    if (!toast || !toast.parentNode) return;
    toast.classList.add('removing');
    setTimeout(() => toast.remove(), 300);
}

function installSweetAlertDefaults() {
    if (!window.Swal || window.Swal.__transalcaDefaults) return;
    const originalFire = window.Swal.fire.bind(window.Swal);
    window.Swal.fire = function (options, ...args) {
        if (typeof options === 'object' && options) {
            if (!options.showCancelButton && !options.timer) {
                options = { timer: 5000, timerProgressBar: true, showConfirmButton: true, ...options };
            }
            const originalDidClose = options.didClose;
            options.didClose = function (...closeArgs) {
                if (typeof originalDidClose === 'function') {
                    originalDidClose.apply(this, closeArgs);
                }
                setTimeout(() => {
                    if (document.querySelector('.modal.show')) {
                        document.body.classList.add('modal-open');
                    }
                }, 100);
            };
        }
        return originalFire(options, ...args);
    };
    window.Swal.__transalcaDefaults = true;
}

const Validator = {
    rules: {},

    setRules(formId, rules) {
        this.rules[formId] = rules;
    },

    initTracking(formId) {
        const form = document.getElementById(formId);
        if (!form) return;
        setTimeout(() => {
            form._initialState = serializeForm(form);
            updateFormSubmitState(formId);
        }, 150);
    },

    validate(formId) {
        const rules = this.rules[formId] || {};
        let isValid = true;
        document.querySelectorAll(`#${formId} .is-invalid`).forEach(el => el.classList.remove('is-invalid'));
        document.querySelectorAll(`#${formId} .is-valid`).forEach(el => el.classList.remove('is-valid'));

        for (const [field, fieldRules] of Object.entries(rules)) {
            const el = document.getElementById(field) || document.querySelector(`#${formId} [name="${cssEscapeValue(field)}"]`);
            if (!el) continue;
            if (el.tagName === 'SELECT') continue;
            const value = el.value.trim();
            let error = '';

            if (el.dataset.externalError) {
                error = el.dataset.externalError;
            } else if (fieldRules.required && !value) {
                error = fieldRules.requiredMsg || 'Este campo es requerido';
            } else if (fieldRules.minLength && value.length < fieldRules.minLength) {
                error = fieldRules.minLengthMsg || `Mínimo ${fieldRules.minLength} caracteres`;
            } else if (fieldRules.maxLength && value.length > fieldRules.maxLength) {
                error = fieldRules.maxLengthMsg || `Máximo ${fieldRules.maxLength} caracteres`;
            } else if (fieldRules.pattern && !fieldRules.pattern.test(value)) {
                error = fieldRules.patternMsg || 'Formato inválido';
            } else if (fieldRules.min !== undefined && parseFloat(value) < fieldRules.min) {
                error = fieldRules.minMsg || `El valor mínimo es ${fieldRules.min}`;
            } else if (fieldRules.email && value && !/^[^@]+@[^@]+\.[^@]+$/.test(value)) {
                error = 'Ingrese un correo válido';
            } else if (fieldRules.match) {
                const matchEl = document.getElementById(fieldRules.match);
                if (matchEl && value !== matchEl.value) {
                    error = fieldRules.matchMsg || 'Los campos no coinciden';
                }
            } else if (fieldRules.custom && !fieldRules.custom(value)) {
                error = fieldRules.customMsg || 'Valor inválido';
            }

            if (error) {
                isValid = false;
                setFieldError(el, error);
            } else if (value) {
                el.classList.add('is-valid');
                el.classList.remove('is-invalid');
                clearFieldError(el);
            }
        }
        document.querySelectorAll(`#${formId} select`).forEach(sel => {
            if (!validateSelectIntegrity(formId, sel)) isValid = false;
        });
        return isValid;
    },

    showServerErrors(formId, errors) {
        if (!errors) return;
        for (const [field, msg] of Object.entries(errors)) {
            const el = document.getElementById(field) || document.querySelector(`#${formId} [name="${cssEscapeValue(field)}"]`);
            if (!el) continue;
            setFieldError(el, msg);
        }
        updateFormSubmitState(formId);
    },

    clearForm(formId) {
        const form = document.getElementById(formId);
        if (form) {
            if (form.dataset.validatorClearing === '1') return;
            form.dataset.validatorClearing = '1';
            form.reset();
            delete form._initialState;
            clearFormValidationState(form);
            setTimeout(() => {
                delete form.dataset.validatorClearing;
            }, 0);
        }
    },

    validateField(formId, field) {
        const rules = this.rules[formId];
        const el = document.querySelector(`#${formId} #${field}`) || document.getElementById(field) || document.querySelector(`#${formId} [name="${cssEscapeValue(field)}"]`);
        if (!el) return true;
        if (el.tagName === 'SELECT') {
            return validateSelectIntegrity(formId, el);
        }
        if (!rules || !rules[field]) return true;
        const fieldRules = rules[field];

        let value = '';
        if (el.tagName === 'SELECT' && el.multiple) {
            const selectedOptions = Array.from(el.selectedOptions).map(opt => opt.value).filter(val => val !== '');
            value = selectedOptions.join(',');
        } else {
            value = el.value.trim();
        }
        let error = '';

        if (el.dataset.externalError) {
            error = el.dataset.externalError;
        } else if (fieldRules.required && !value) {
            error = fieldRules.requiredMsg || 'Este campo es requerido';
        } else if (fieldRules.minLength && value.length < fieldRules.minLength) {
            error = fieldRules.minLengthMsg || `Mínimo ${fieldRules.minLength} caracteres`;
        } else if (fieldRules.maxLength && value.length > fieldRules.maxLength) {
            error = fieldRules.maxLengthMsg || `Máximo ${fieldRules.maxLength} caracteres`;
        } else if (fieldRules.pattern && !fieldRules.pattern.test(value)) {
            error = fieldRules.patternMsg || 'Formato inválido';
        } else if (fieldRules.min !== undefined && parseFloat(value) < fieldRules.min) {
            error = fieldRules.minMsg || `El valor mínimo es ${fieldRules.min}`;
        } else if (fieldRules.email && value && !/^[^@]+@[^@]+\.[^@]+$/.test(value)) {
            error = 'Ingrese un correo válido';
        } else if (fieldRules.match) {
            const matchEl = document.getElementById(fieldRules.match);
            if (matchEl && value !== matchEl.value) {
                error = fieldRules.matchMsg || 'Los campos no coinciden';
            }
        } else if (fieldRules.custom && !fieldRules.custom(value)) {
            error = fieldRules.customMsg || 'Valor inválido';
        }

        if (error) {
            setFieldError(el, error);
            return false;
        } else if (value) {
            el.classList.add('is-valid');
            el.classList.remove('is-invalid');
            clearFieldError(el);
            syncSelect2ValidationState(el);
        } else {
            el.classList.remove('is-invalid', 'is-valid');
            clearFieldError(el);
            syncSelect2ValidationState(el);
        }
        return true;
    },

    setupRealtime(formId) {
        const form = document.getElementById(formId);
        if (!form) return;
        if (form.dataset.validatorRealtimeBound === '1') return;
        form.dataset.validatorRealtimeBound = '1';

        const rules = this.rules[formId];
        if (rules) {
            for (const [field, fieldRules] of Object.entries(rules)) {
                if (fieldRules && fieldRules.maxLength) {
                    const el = document.getElementById(field) || document.querySelector(`#${formId} [name="${cssEscapeValue(field)}"]`);
                    if (el && !el.hasAttribute('maxlength')) {
                        el.setAttribute('maxlength', fieldRules.maxLength);
                    }
                }
            }
        }

        form.querySelectorAll('input, select, textarea').forEach(el => {
            const handler = () => {
                if (el.id) {
                    Validator.validateField(formId, el.id);
                } else {
                    el.classList.remove('is-invalid');
                    const fb = el.parentNode.querySelector('.invalid-feedback');
                    if (fb) {
                        fb.style.display = 'none';
                        fb.textContent = '';
                    }
                }
                if (form._initialState) {
                    form._isDirty = serializeForm(form) !== form._initialState;
                } else {
                    form._isDirty = true;
                }
                updateFormSubmitState(formId);
            };
            el.addEventListener('input', () => {
                delete el.dataset.externalError;
                handler();
            });
            el.addEventListener('change', handler);
        });
        form.addEventListener('reset', () => setTimeout(() => {
            if (form.dataset.validatorClearing === '1') return;
            clearFormValidationState(form);
            delete form._initialState;
            updateFormSubmitState(formId);
        }, 0));
    }
};

function clearFormValidationState(form) {
    if (!form) return;
    form.querySelectorAll('.is-invalid, .is-valid').forEach(el => {
        el.classList.remove('is-invalid', 'is-valid');
    });
    form.querySelectorAll('.invalid-feedback').forEach(el => {
        el.style.display = 'none';
        el.textContent = '';
    });
    if (window.jQuery && window.jQuery.fn?.select2) {
        form.querySelectorAll('select').forEach(select => {
            if (window.jQuery(select).hasClass('select2-hidden-accessible')) {
                window.jQuery(select).trigger('change.select2');
            }
            syncSelect2ValidationState(select);
        });
    }
}

function checkPasswordStrength(password) {
    let score = 0;
    if (password.length >= 8) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[a-z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[@$!%*?&#.]/.test(password)) score++;
    if (score <= 2) return 'weak';
    if (score <= 3) return 'medium';
    return 'strong';
}

function updatePasswordStrength(inputId, barId) {
    const input = document.getElementById(inputId);
    const bar = document.getElementById(barId);
    if (!input || !bar) return;
    input.addEventListener('input', () => {
        const strength = checkPasswordStrength(input.value);
        bar.className = `bar ${strength}`;
    });
}

async function apiCall(url, method = 'GET', data = null) {
    try {
        const opts = { method, credentials: 'same-origin' };
        if (data && method !== 'GET') {
            if (data instanceof FormData) {
                opts.body = data;
            } else {
                opts.headers = { 'Content-Type': 'application/json' };
                opts.body = JSON.stringify(data);
            }
        }
        const res = await fetch(url, opts);
        const json = await res.json();
        if (!res.ok) {
            return json && typeof json === 'object'
                ? json
                : { status: 'error', message: 'Error en la solicitud.' };
        }
        if (method !== 'GET' && json && json.status !== 'error') {
            if (url.startsWith('/api/modulos') || url.startsWith('/api/roles')) {
                try { sessionStorage.removeItem(ADMIN_SIDEBAR_CACHE_KEY); } catch (e) { }
                renderDynamicSidebar(true);
            }
            if (url.startsWith('/api/profile') || url.startsWith('/api/users')) {
                try { sessionStorage.removeItem(ADMIN_SESSION_CACHE_KEY); } catch (e) { }
                loadNavSession();
            }
        }
        return json;
    } catch (e) {
        return { status: 'error', message: e.message || 'Error de conexion.' };
    }
}

async function saveWithValidation(formId, url, method, successMsg, callback) {
    if (!Validator.validate(formId)) {
        showToast('Corrija los errores del formulario', 'warning');
        return;
    }
    const form = document.getElementById(formId);
    const data = {};
    form.querySelectorAll('input, select, textarea').forEach(el => {
        if (el.name) data[el.name] = el.type === 'number' ? parseFloat(el.value) || 0 : el.value;
    });
    try {
        const res = await apiCall(url, method, data);
        if (res.status === 'error') {
            if (res.errors) Validator.showServerErrors(formId, res.errors);
            showToast(res.message, 'error');
            return;
        }
        showToast(successMsg || res.message, 'success');
        if (callback) callback(res);
    } catch (e) { }
}

async function loadSucursales(selectId, includeAll = true) {
    try {
        const res = await apiCall('/api/sucursales/active');
        const select = document.getElementById(selectId);
        if (!select) return;
        if (select.multiple) {
            select.innerHTML = '';
        } else {
            select.innerHTML = includeAll ? '<option value="">Todas las sucursales</option>' : '<option value="">Seleccione sucursal</option>';
        }
        (res.data || []).forEach(s => {
            select.innerHTML += `<option value="${s.id}">${s.nombre}</option>`;
        });
    } catch (e) { }
}

function confirmAction(message, callback, options = {}) {
    const text = normalizeSystemMessage(message || 'Confirme la accion.');
    if (window.Swal) {
        Swal.fire({
            icon: options.type || 'warning',
            title: text,
            showCancelButton: true,
            confirmButtonText: options.confirmText || 'Aceptar',
            cancelButtonText: options.cancelText || 'Cancelar',
            confirmButtonColor: options.confirmColor || '#e95d0f'
        }).then(result => {
            if (result.isConfirmed && typeof callback === 'function') callback();
        });
        return;
    }
    let modalEl = document.getElementById('systemConfirmModal');
    if (!modalEl) {
        modalEl = document.createElement('div');
        modalEl.className = 'modal fade';
        modalEl.id = 'systemConfirmModal';
        modalEl.tabIndex = -1;
        modalEl.innerHTML = `<div class="modal-dialog modal-sm modal-dialog-centered"><div class="modal-content">
            <div class="modal-header"><h5 class="modal-title">Confirmar accion</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
            <div class="modal-body"><p class="mb-0" id="systemConfirmText"></p></div>
            <div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button><button type="button" class="btn btn-orange" id="systemConfirmAccept">Aceptar</button></div>
        </div></div>`;
        document.body.appendChild(modalEl);
    }
    modalEl.querySelector('#systemConfirmText').textContent = text;
    const accept = modalEl.querySelector('#systemConfirmAccept');
    const cloned = accept.cloneNode(true);
    accept.parentNode.replaceChild(cloned, accept);
    const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
    cloned.addEventListener('click', () => {
        modal.hide();
        if (typeof callback === 'function') callback();
    }, { once: true });
    modal.show();
}

function setButtonLoading(button, loading, text) {
    const btn = typeof button === 'string' ? document.querySelector(button) : button;
    if (!btn) return;
    if (loading) {
        btn.dataset.originalHtml = btn.dataset.originalHtml || btn.innerHTML;
        btn.dataset.loading = '1';
        btn.disabled = true;
        btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>${escapeHtml(text || 'Procesando...')}`;
    } else {
        btn.disabled = false;
        if (btn.dataset.originalHtml) btn.innerHTML = btn.dataset.originalHtml;
        delete btn.dataset.originalHtml;
        delete btn.dataset.loading;
    }
}

function serializeForm(form) {
    const data = {};
    form.querySelectorAll('input, select, textarea').forEach(el => {
        if (!el.id && !el.name) return;
        const key = el.id || el.name;
        if (el.type === 'checkbox' || el.type === 'radio') {
            data[key] = el.checked;
        } else {
            data[key] = el.value.trim();
        }
    });
    return JSON.stringify(data);
}

function formHasMissingRequired(formId, form) {
    const rules = Validator.rules[formId];
    if (!rules) return false;
    for (const [field, fieldRules] of Object.entries(rules)) {
        if (!fieldRules || !fieldRules.required) continue;
        const el = document.querySelector(`#${formId} #${cssEscapeValue(field)}`) || document.getElementById(field) || form.querySelector(`[name="${cssEscapeValue(field)}"]`);
        if (!el || el.disabled) continue;
        let value = '';
        if (el.tagName === 'SELECT' && el.multiple) {
            value = Array.from(el.selectedOptions).map(opt => opt.value).filter(val => val !== '').join(',');
        } else {
            value = (el.value || '').trim();
        }
        if (!value) return true;
    }
    return false;
}

function updateFormSubmitState(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    const modal = form.closest('.modal-content') || form;
    const hasErrors = !!form.querySelector('.is-invalid');
    const missingRequired = formHasMissingRequired(formId, form);
    const isDirty = form._initialState ? (serializeForm(form) !== form._initialState) : true;
    modal.querySelectorAll('button[type="submit"], button[onclick*="save"], button[onclick*="Save"], #btnSaveVehicle, #btnSavePromo, button[onclick*="change"], button[onclick*="Change"], #btnChangePassword, .btn-success').forEach(btn => {
        if (!btn.dataset.loading) {
            btn.disabled = hasErrors || missingRequired || (form._initialState ? !isDirty : false);
        }
    });
}

function inputNumericMode(input) {
    const key = `${input.id || ''} ${input.name || ''}`.toLowerCase();
    if (key.includes('search') || input.type === 'search' || input.classList.contains('auto-table-search') || input.classList.contains('table-search-input')) return '';
    if (input.dataset.numeric === 'decimal') return 'decimal';
    if (input.dataset.numeric === 'integer') return 'integer';
    if (input.type === 'number') {
        return ['precio', 'monto', 'tasa', 'unitario', 'total'].some(token => key.includes(token)) ? 'decimal' : 'integer';
    }
    if (key.includes('telefono') || key.includes('phone')) return 'phone';
    if (['cedula', 'rif', 'cantidad', 'duracion', 'kilometraje', 'anio', 'ano', 'puntos', 'stock'].some(token => key.includes(token))) return 'integer';
    return '';
}

function sanitizeNumericValue(value, mode) {
    let text = String(value || '');
    if (mode === 'phone' || mode === 'integer') return text.replace(/\D/g, '');
    if (mode === 'decimal') {
        text = text.replace(',', '.').replace(/[^0-9.]/g, '');
        const parts = text.split('.');
        return parts.length > 1 ? `${parts.shift()}.${parts.join('').slice(0, 2)}` : text;
    }
    return text;
}

function bindInputGuards() {
    if (document.body.dataset.inputGuardsBound === '1') return;
    document.body.dataset.inputGuardsBound = '1';
    document.body.addEventListener('beforeinput', event => {
        const input = event.target.closest?.('input');
        if (!input || event.inputType?.startsWith('delete')) return;
        const mode = inputNumericMode(input);
        if (!mode || event.data == null) return;
        const allowed = mode === 'decimal' ? /^[0-9.,]+$/ : /^\d+$/;
        if (!allowed.test(event.data)) event.preventDefault();
    });
    document.body.addEventListener('input', event => {
        const input = event.target.closest?.('input');
        if (!input) return;
        const mode = inputNumericMode(input);
        if (!mode) return;
        const clean = sanitizeNumericValue(input.value, mode);
        if (input.value !== clean) input.value = clean;
    });
    document.body.addEventListener('paste', event => {
        const input = event.target.closest?.('input');
        if (!input || inputNumericMode(input) !== 'phone') return;
        const group = input.closest('.input-group');
        const prefixSelect = group?.querySelector('select');
        if (!prefixSelect) return;
        const pasted = (event.clipboardData || window.clipboardData)?.getData('text') || '';
        const parsed = splitPhoneValue(pasted, '');
        if (parsed.prefix && PHONE_PREFIXES.includes(parsed.prefix) && parsed.number) {
            event.preventDefault();
            prefixSelect.value = parsed.prefix;
            input.value = parsed.number;
            prefixSelect.dispatchEvent(new Event('change', { bubbles: true }));
            input.dispatchEvent(new Event('input', { bubbles: true }));
        }
    });
}

const formDrafts = {};

function modalRecordKey(form) {
    const editField = form.querySelector('input[id^="edit"], input[name^="old_"], input[id^="old_"], input[name="id"], input[id="id"]');
    if (editField) {
        return `${form.id || 'form'}:${(editField.value || '').trim() || 'new'}`;
    }
    const idField = form.querySelector('input[name*="codigo"], input[name*="cedula"], input[name*="rif"], input[name*="placa"]');
    const val = idField ? (idField.value || '').trim() : '';
    return `${form.id || 'form'}:${val || 'new'}`;
}

function serializeDraft(form) {
    const data = {};
    form.querySelectorAll('input, select, textarea').forEach(el => {
        if (!el.name && !el.id) return;
        if (el.type === 'file' || el.type === 'password') return;
        const key = el.id || el.name;
        if (el.type === 'checkbox' || el.type === 'radio') data[key] = el.checked;
        else if (el.multiple) data[key] = Array.from(el.selectedOptions).map(opt => opt.value);
        else data[key] = el.value;
    });
    return data;
}

function draftHasContent(form, data) {
    return Object.entries(data).some(([key, value]) => {
        const el = document.getElementById(key) || form.querySelector(`[name="${cssEscapeValue(key)}"]`);
        if (!el || el.type === 'hidden') return false;
        if (Array.isArray(value)) return value.length > 0;
        if (typeof value === 'boolean') return false;
        return String(value || '').trim() !== '';
    });
}

function saveModalDraft(form) {
    if (!form || !form.id) return;
    if (form._initialState !== undefined && serializeForm(form) === form._initialState) {
        clearModalDraft(form);
        return;
    }
    const data = serializeDraft(form);
    if (!draftHasContent(form, data)) {
        clearModalDraft(form);
        return;
    }
    formDrafts[modalRecordKey(form)] = data;
}

function clearModalDraft(form) {
    if (form) delete formDrafts[modalRecordKey(form)];
}

function draftFieldValue(el) {
    if (el.type === 'checkbox' || el.type === 'radio') return el.checked;
    if (el.multiple) return Array.from(el.selectedOptions).map(opt => opt.value);
    return el.value;
}

function restoreModalDrafts(modal) {
    modal.querySelectorAll('form').forEach(form => {
        if (!form.id) return;
        if (form._initialState === undefined) form._initialState = serializeForm(form);
        const data = formDrafts[modalRecordKey(form)];
        if (!data) { updateFormSubmitState(form.id); return; }
        const changedSelects = [];
        Object.entries(data).forEach(([key, value]) => {
            const el = document.getElementById(key) || form.querySelector(`[name="${cssEscapeValue(key)}"]`);
            if (!el || el.type === 'file') return;
            const original = draftFieldValue(el);
            let changed = false;
            if (el.type === 'checkbox' || el.type === 'radio') {
                changed = !!original !== !!value;
                if (changed) el.checked = !!value;
            } else if (el.multiple) {
                const arr = Array.isArray(value) ? value : [];
                changed = JSON.stringify(original) !== JSON.stringify(arr);
                if (changed) {
                    Array.from(el.options).forEach(opt => { opt.selected = arr.includes(opt.value); });
                    changedSelects.push(el);
                }
            } else {
                changed = String(original ?? '') !== String(value ?? '');
                if (changed) {
                    el.value = value;
                    if (el.tagName === 'SELECT') changedSelects.push(el);
                }
            }
            if (changed && el.id) Validator.validateField(form.id, el.id);
        });
        if (window.jQuery && window.jQuery.fn?.select2) {
            changedSelects.forEach(sel => {
                if (window.jQuery(sel).hasClass('select2-hidden-accessible')) window.jQuery(sel).trigger('change.select2');
            });
        }
        form._isDirty = form._initialState ? (serializeForm(form) !== form._initialState) : true;
        updateFormSubmitState(form.id);
    });
}

function bindModalDismissReasons() {
    if (document.body.dataset.modalDismissBound === '1') return;
    document.body.dataset.modalDismissBound = '1';
    document.addEventListener('mousedown', event => {
        const modal = event.target.closest ? event.target.closest('.modal') : null;
        if (!modal) return;
        if (event.target === modal) { modal._dismissReason = 'x'; return; }
        if (event.target.closest('.btn-close, [data-modal-close]')) { modal._dismissReason = 'x'; return; }
        if (event.target.closest('[data-bs-dismiss="modal"]')) { modal._dismissReason = 'cancel'; }
    }, true);
    document.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        const modal = document.querySelector('.modal.show');
        if (modal) modal._dismissReason = 'x';
    }, true);
}

function bindModalValidationReset() {
    document.querySelectorAll('.modal').forEach(modal => {
        if (modal.dataset.validationResetBound) return;
        modal.dataset.validationResetBound = '1';
        modal.addEventListener('shown.bs.modal', () => {
            enhanceSearchableSelects(modal);
            setupImageRemovers(modal);
            setTimeout(() => restoreModalDrafts(modal), 200);
        });
        modal.addEventListener('hidden.bs.modal', () => {
            const reason = modal._dismissReason;
            delete modal._dismissReason;
            modal.querySelectorAll('form').forEach(form => {
                if (reason === 'x') {
                    saveModalDraft(form);
                } else {
                    clearModalDraft(form);
                }
                Validator.clearForm(form.id);
            });
            cleanupUiLocks();
        });
    });
}

function cleanupUiLocks() {
    const hasShownModal = !!document.querySelector('.modal.show');
    if (!hasShownModal) {
        document.querySelectorAll('.modal-backdrop').forEach(el => el.remove());
        document.body.classList.remove('modal-open');
        document.body.style.removeProperty('overflow');
        document.body.style.removeProperty('padding-right');
    }
}

function bindReliableSidebarNavigation() {
    if (!document.body || document.body.dataset.sidebarNavBound === '1') return;
    document.body.dataset.sidebarNavBound = '1';
    document.body.addEventListener('click', (e) => {
        if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        const link = e.target.closest('#adminSidebar a.nav-link[href]');
        if (!link) return;
        const href = (link.getAttribute('href') || '').trim();
        if (!href || href === '#' || href.startsWith('javascript:')) return;
        e.preventDefault();
        const sidebar = document.getElementById('adminSidebar');
        if (sidebar) {
            try {
                sessionStorage.setItem('adminSidebarScrollTop', String(sidebar.scrollTop));
            } catch (err) { }
        }
        if (href === window.location.pathname && !window.location.search) {
            if (window.innerWidth <= 768) {
                closeAdminSidebar();
            }
            return;
        }
        if (sidebar) {
            sidebar.querySelectorAll('a.nav-link.active').forEach(el => el.classList.remove('active'));
            link.classList.add('active');
        }
        window.location.assign(href);
    });
}

function ensureResponsiveTables(root = document) {
    const scope = root instanceof Element ? root : document;
    scope.querySelectorAll('.card-body > table, .card > table').forEach(table => {
        if (!table.parentElement.classList.contains('table-responsive')) {
            const wrap = document.createElement('div');
            wrap.className = 'table-responsive mb-0';
            table.parentNode.insertBefore(wrap, table);
            wrap.appendChild(table);
        }
    });
}

let select2AssetsPromise = null;
let domEnhancementTimer = null;
let domEnhancementRunning = false;
let adminNotificationsInterval = null;
let ratesFetchPromise = null;

function getCspNonce() {
    const el = document.querySelector('script[nonce], style[nonce]');
    return el ? (el.nonce || el.getAttribute('nonce') || '') : '';
}

function ensureSelect2Assets() {
    if (!window.jQuery) return Promise.resolve(false);
    if (window.jQuery?.fn?.select2) return Promise.resolve(true);
    if (select2AssetsPromise) return select2AssetsPromise;
    const nonce = getCspNonce();
    const cssId = 'transalca-select2-css';
    if (!document.getElementById(cssId)) {
        const link = document.createElement('link');
        link.id = cssId;
        link.rel = 'stylesheet';
        link.href = '/public/select2/select2.min.css';
        if (nonce) link.nonce = nonce;
        document.head.appendChild(link);
    }
    select2AssetsPromise = new Promise(resolve => {
        const scriptId = 'transalca-select2-js';
        const existing = document.getElementById(scriptId);
        const finalize = () => resolve(!!window.jQuery?.fn?.select2);
        if (existing) {
            if (window.jQuery?.fn?.select2) return finalize();
            existing.addEventListener('load', finalize, { once: true });
            existing.addEventListener('error', () => resolve(false), { once: true });
            return;
        }
        const script = document.createElement('script');
        script.id = scriptId;
        script.src = '/public/select2/select2.min.js';
        if (nonce) script.nonce = nonce;
        script.async = true;
        script.onload = finalize;
        script.onerror = () => resolve(false);
        document.body.appendChild(script);
    });
    return select2AssetsPromise;
}

function enhanceSearchableSelects(root = document) {
    const scope = root instanceof Element ? root : document;
    const selects = Array.from(scope.querySelectorAll('select.form-select'));
    if (!selects.length) return;
    scope.querySelectorAll('.select-search-input').forEach(node => node.remove());
    ensureSelect2Assets().then(ready => {
        if (!ready || !window.jQuery) return;
        selects.forEach(select => {
            if (select.closest('.input-group')) return;
            if (select.hasAttribute('data-no-select2') || select.classList.contains('no-select2')) return;
            const $select = window.jQuery(select);
            const modal = select.closest('.modal');
            const modalId = modal?.id || '';
            const currentParent = select.dataset.select2Parent || '';
            const shouldRebuild = select.dataset.select2Ready === '1' && currentParent !== modalId;
            if (shouldRebuild && $select.hasClass('select2-hidden-accessible')) {
                $select.select2('destroy');
            }
            const optionsCount = String(select.options?.length || 0);
            if ($select.hasClass('select2-hidden-accessible') && select.dataset.select2OptionsCount !== optionsCount) {
                select.dataset.select2OptionsCount = optionsCount;
                $select.select2('destroy');
            }
            if (!$select.hasClass('select2-hidden-accessible')) {
                const firstEmptyOption = select.querySelector('option[value=""]');
                const config = {
                    width: select.style.width || '100%',
                    minimumResultsForSearch: select.hasAttribute('data-no-search') ? Infinity : 0
                };
                if (firstEmptyOption) {
                    const rawText = firstEmptyOption.textContent.trim();
                    const lowerText = rawText.toLowerCase();
                    const isAllOption = lowerText === 'todos' || lowerText === 'todas' || lowerText.startsWith('todos ') || lowerText.startsWith('todas ');
                    if (!isAllOption) {
                        config.placeholder = rawText;
                        config.allowClear = true;
                    }
                }
                if (modal) config.dropdownParent = window.jQuery(modal);
                $select.select2(config);
                select.dataset.select2Ready = '1';
                select.dataset.select2Parent = modalId;
                select.dataset.select2OptionsCount = optionsCount;
            }
            $select.off('.transalcaSelect2');
            $select.on('change.transalcaSelect2 select2:select.transalcaSelect2 select2:clear.transalcaSelect2', () => {
                if (select.form?.id && select.id) {
                    Validator.validateField(select.form.id, select.id);
                    updateFormSubmitState(select.form.id);
                } else {
                    clearFieldError(select);
                }
            });
            syncSelect2ValidationState(select);
        });
    });
}

function extractCleanCellText(cellNode, originalCellNode = null) {
    if (!cellNode) return '';
    const clone = cellNode.cloneNode(true);
    clone.querySelectorAll('select').forEach((sel, selIdx) => {
        const origSel = originalCellNode ? originalCellNode.querySelectorAll('select')[selIdx] : null;
        let valText = '';
        if (origSel && origSel.selectedIndex >= 0 && origSel.options[origSel.selectedIndex]) {
            valText = origSel.options[origSel.selectedIndex].text || origSel.options[origSel.selectedIndex].textContent || '';
        } else {
            const selectedOpt = sel.querySelector('option[selected]') || (sel.selectedIndex >= 0 ? sel.options[sel.selectedIndex] : null);
            valText = selectedOpt ? (selectedOpt.innerText || selectedOpt.textContent || '') : (sel.value || '');
        }
        sel.replaceWith(document.createTextNode(valText.trim()));
    });
    clone.querySelectorAll('input, textarea').forEach((inp, inpIdx) => {
        const origInp = originalCellNode ? originalCellNode.querySelectorAll('input, textarea')[inpIdx] : null;
        if (inp.type === 'checkbox' || inp.type === 'radio') {
            const isChecked = origInp ? origInp.checked : (inp.checked || inp.hasAttribute('checked'));
            inp.replaceWith(document.createTextNode(isChecked ? 'Sí' : 'No'));
        } else {
            const val = origInp ? (origInp.value ?? inp.value) : (inp.value || inp.getAttribute('value') || '');
            inp.replaceWith(document.createTextNode(val));
        }
    });
    clone.querySelectorAll('button, .btn, .btn-icon, script, style').forEach(el => el.remove());
    let text = clone.innerText || clone.textContent || '';
    return text.replace(/\s+/g, ' ').trim();
}

class TablePaginator {
    constructor(element, options) {
        this.element = typeof element === 'string' ? document.getElementById(element) : element;
        if (!this.element) return;
        this.isTable = this.element.tagName === 'TABLE';
        this.tbody = this.isTable ? this.element.querySelector('tbody') : this.element;
        if (this.tbody) {
            this.tbody._paginator = this;
            const parentTable = this.tbody.closest('table');
            if (parentTable) parentTable._paginator = this;
        }
        if (this.element) {
            this.element._paginator = this;
            const parentTable = this.element.closest('table');
            if (parentTable) parentTable._paginator = this;
        }
        window._lastActiveTablePaginator = this;
        this.allData = options.allData || [];
        this.perPage = options.perPage || 30;
        this.currentPage = 1;
        this.renderRow = options.renderRow;
        this.onEmpty = options.onEmpty || (() => {
            return this.isTable
                ? '<tr><td colspan="20" class="text-center py-4 text-muted">No se encontraron registros</td></tr>'
                : '<div class="p-3 text-muted text-center">No se encontraron registros</div>';
        });
        this.searchSelector = options.searchSelector;
        this.filterSelectors = options.filterSelectors || [];
        this.itemName = options.itemName || 'registros';

        this.initDom();
        this.initEvents();
        this.apply();
    }

    initDom() {
        const card = this.element.closest('.card') || this.element.parentElement;
        if (card && !card.classList.contains('mb-3') && !card.classList.contains('mb-4')) {
            card.classList.add('mb-3');
        }
        let pInfo = card.nextElementSibling && card.nextElementSibling.classList.contains('pagination-info-wrap')
            ? card.nextElementSibling
            : null;
        if (!pInfo) {
            pInfo = document.createElement('div');
            pInfo.className = 'd-flex justify-content-between align-items-center px-2 mb-4 pagination-info-wrap';
            pInfo.innerHTML = `
                <div class="d-flex align-items-center gap-3">
                    <div class="text-muted paginator-info" style="font-size: 1.05rem;">Mostrando 0 a 0 de 0 registros</div>
                    <div class="d-flex align-items-center gap-2">
                        <span class="text-muted" style="white-space: nowrap; font-size: 1.05rem;">Mostrar:</span>
                        <select class="form-select paginator-limit-select" data-no-select2="true" style="min-width: 100px; height: 42px; font-size: 1.05rem; border-radius: 8px; cursor: pointer; padding: 0.4rem 2.5rem 0.4rem 1.2rem;">
                            <option value="10">10</option>
                            <option value="20">20</option>
                            <option value="30">30</option>
                        </select>
                    </div>
                </div>
                <nav aria-label="Navegación">
                    <ul class="pagination pagination-sm mb-0 animate-fade-in paginator-controls">
                    </ul>
                </nav>
            `;
            card.parentNode.insertBefore(pInfo, card.nextSibling);
        }
        this.infoEl = pInfo.querySelector('.paginator-info');
        this.controlsEl = pInfo.querySelector('.paginator-controls');
        this.limitSelect = pInfo.querySelector('.paginator-limit-select');
    }

    getSearchInputElement() {
        if (this.searchInput && document.contains(this.searchInput)) {
            return this.searchInput;
        }
        let el = null;
        if (this.searchSelector) {
            el = document.querySelector(this.searchSelector);
        }
        if (!el) {
            const card = this.element.closest('.card') || this.element.parentElement;
            el = card?.previousElementSibling?.querySelector?.('input[type="search"], input[id*="search" i], .auto-table-search, input[placeholder*="buscar" i]') ||
                card?.querySelector?.('input[id*="search" i], input[name*="search" i], .table-search-input, input[placeholder*="buscar" i]') ||
                document.querySelector('.content-area input[type="search"], .content-area input[id*="search" i], .content-area .auto-table-search');
        }
        if (el) {
            this.searchInput = el;
        }
        return el;
    }

    initEvents() {
        const searchInput = this.getSearchInputElement();

        if (searchInput) {
            searchInput.addEventListener('input', () => {
                this.currentPage = 1;
                this.apply();
            });
            this.searchInput = searchInput;
        }

        this.filterSelectors.forEach(f => {
            const el = document.querySelector(f.selector);
            if (el) {
                el.addEventListener('change', () => {
                    this.currentPage = 1;
                    this.apply();
                });
            }
        });

        if (this.limitSelect) {
            this.limitSelect.value = this.perPage;
            const handleChange = () => {
                this.perPage = parseInt(this.limitSelect.value) || 30;
                this.currentPage = 1;
                this.apply();
            };
            this.limitSelect.addEventListener('change', handleChange);
            if (window.jQuery) {
                window.jQuery(this.limitSelect).on('change', handleChange);
            }
        }
    }

    updateData(newData) {
        this.allData = newData || [];
        this.currentPage = 1;
        this.apply();
    }

    getFilteredData() {
        let filtered = [...this.allData];

        const searchEl = this.getSearchInputElement();
        if (searchEl && searchEl.value) {
            const rawQ = searchEl.value.trim().toLowerCase();
            if (rawQ) {
                const qWords = rawQ.split(/\s+/).filter(Boolean);
                filtered = filtered.filter((item, index) => {
                    let objText = Object.values(item)
                        .filter(v => v !== null && v !== undefined && typeof v !== 'object')
                        .map(v => String(v))
                        .join(' ')
                        .toLowerCase();

                    let renderedText = '';
                    if (typeof this.renderRow === 'function') {
                        try {
                            const rowRes = this.renderRow(item, index);
                            if (typeof rowRes === 'string') {
                                renderedText = rowRes.replace(/<[^>]*>/g, ' ').toLowerCase();
                            } else if (rowRes instanceof HTMLElement) {
                                renderedText = (rowRes.innerText || rowRes.textContent || '').toLowerCase();
                            }
                        } catch (e) { }
                    }

                    const combinedText = `${objText} ${renderedText}`;
                    return qWords.every(word => combinedText.includes(word));
                });
            }
        }

        this.filterSelectors.forEach(f => {
            const el = document.querySelector(f.selector);
            if (el && el.value !== '' && el.value !== 'all' && el.value !== 'todos') {
                const val = el.value;
                filtered = filtered.filter(item => f.filterFn(item, val));
            }
        });

        return filtered;
    }

    getExportData() {
        const filtered = this.getFilteredData();
        const table = this.tbody ? this.tbody.closest('table') : (this.isTable ? this.element : null);
        if (!table) return { headers: [], rows: [] };

        const ths = Array.from(table.querySelectorAll('thead th'));
        const validColIndices = [];
        const headers = [];
        const ignoredHeaders = ['acciones', 'accion', 'opciones', 'opcion', 'foto', 'imagen', 'img', 'qr'];

        ths.forEach((th, idx) => {
            const text = th.textContent.trim();
            const lower = text.toLowerCase();
            if (ignoredHeaders.includes(lower) || !text) return;
            validColIndices.push(idx);
            headers.push(text);
        });

        if (validColIndices.length === 0) {
            ths.forEach((th, idx) => {
                validColIndices.push(idx);
                headers.push(th.textContent.trim() || `Columna ${idx + 1}`);
            });
        }

        const rows = [];
        filtered.forEach((item, index) => {
            if (typeof this.renderRow === 'function') {
                const tempTr = document.createElement('tr');
                const rowOutput = this.renderRow(item, index);
                if (typeof rowOutput === 'string') {
                    tempTr.innerHTML = rowOutput;
                } else if (rowOutput instanceof HTMLElement) {
                    tempTr.appendChild(rowOutput);
                }
                const tds = Array.from(tempTr.children);
                const rowData = validColIndices.map(colIdx => {
                    const cell = tds[colIdx];
                    return extractCleanCellText(cell);
                });
                rows.push(rowData);
            } else {
                const rowData = Object.values(item).map(v => String(v ?? ''));
                rows.push(rowData);
            }
        });

        return { headers, rows };
    }

    apply() {
        const filtered = this.getFilteredData();
        const total = filtered.length;
        const pages = Math.ceil(total / this.perPage);
        if (this.currentPage > pages && pages > 0) {
            this.currentPage = pages;
        }

        const start = total ? (this.currentPage - 1) * this.perPage + 1 : 0;
        const end = Math.min(this.currentPage * this.perPage, total);

        if (this.infoEl) {
            this.infoEl.textContent = `Mostrando ${start} a ${end} de ${total} ${this.itemName}`;
        }

        if (!this.tbody) return;
        this.tbody.innerHTML = '';
        if (total === 0) {
            this.tbody.innerHTML = this.onEmpty();
            if (this.controlsEl) this.controlsEl.innerHTML = '';
            return;
        }

        const pageData = filtered.slice((this.currentPage - 1) * this.perPage, this.currentPage * this.perPage);
        pageData.forEach((item, index) => {
            const actualIndex = (this.currentPage - 1) * this.perPage + index;
            const trHtmlOrEl = this.renderRow(item, actualIndex);
            if (typeof trHtmlOrEl === 'string') {
                this.tbody.innerHTML += trHtmlOrEl;
            } else if (trHtmlOrEl instanceof HTMLElement) {
                this.tbody.appendChild(trHtmlOrEl);
            }
        });

        hydrateDualPrices(this.tbody);
        normalizeActionButtons(this.tbody);

        this.renderControls(total, pages);
    }

    renderControls(total, pages) {
        if (!this.controlsEl) return;
        this.controlsEl.innerHTML = '';
        if (pages <= 1) return;

        const page = this.currentPage;

        const prevLi = document.createElement('li');
        prevLi.className = `page-item ${page === 1 ? 'disabled' : ''}`;
        prevLi.innerHTML = `<a class="page-link" href="#"><i class="bi bi-chevron-left"></i></a>`;
        if (page > 1) {
            prevLi.querySelector('a').addEventListener('click', (e) => {
                e.preventDefault();
                this.currentPage = page - 1;
                this.apply();
            });
        }
        this.controlsEl.appendChild(prevLi);

        const maxVisible = 5;
        let startPage = Math.max(1, page - Math.floor(maxVisible / 2));
        let endPage = startPage + maxVisible - 1;

        if (endPage > pages) {
            endPage = pages;
            startPage = Math.max(1, endPage - maxVisible + 1);
        }

        if (startPage > 1) {
            const firstLi = document.createElement('li');
            firstLi.className = 'page-item';
            firstLi.innerHTML = `<a class="page-link" href="#">1</a>`;
            firstLi.querySelector('a').addEventListener('click', (e) => {
                e.preventDefault();
                this.currentPage = 1;
                this.apply();
            });
            this.controlsEl.appendChild(firstLi);

            if (startPage > 2) {
                const ellipsisLi = document.createElement('li');
                ellipsisLi.className = 'page-item disabled';
                ellipsisLi.innerHTML = `<span class="page-link">...</span>`;
                this.controlsEl.appendChild(ellipsisLi);
            }
        }

        for (let i = startPage; i <= endPage; i++) {
            const li = document.createElement('li');
            li.className = `page-item ${page === i ? 'active' : ''}`;
            li.innerHTML = `<a class="page-link" href="#">${i}</a>`;
            li.querySelector('a').addEventListener('click', (e) => {
                e.preventDefault();
                this.currentPage = i;
                this.apply();
            });
            this.controlsEl.appendChild(li);
        }

        if (endPage < pages) {
            if (endPage < pages - 1) {
                const ellipsisLi = document.createElement('li');
                ellipsisLi.className = 'page-item disabled';
                ellipsisLi.innerHTML = `<span class="page-link">...</span>`;
                this.controlsEl.appendChild(ellipsisLi);
            }
            const lastLi = document.createElement('li');
            lastLi.className = 'page-item';
            lastLi.innerHTML = `<a class="page-link" href="#">${pages}</a>`;
            lastLi.querySelector('a').addEventListener('click', (e) => {
                e.preventDefault();
                this.currentPage = pages;
                this.apply();
            });
            this.controlsEl.appendChild(lastLi);
        }

        const nextLi = document.createElement('li');
        nextLi.className = `page-item ${page === pages ? 'disabled' : ''}`;
        nextLi.innerHTML = `<a class="page-link" href="#"><i class="bi bi-chevron-right"></i></a>`;
        if (page < pages) {
            nextLi.querySelector('a').addEventListener('click', (e) => {
                e.preventDefault();
                this.currentPage = page + 1;
                this.apply();
            });
        }
        this.controlsEl.appendChild(nextLi);
    }
}

async function exportCurrentModuleTable(format = 'pdf', options = {}) {
    try {
        const safeFormat = (format || 'pdf').toLowerCase();
        const validFormats = ['pdf', 'excel', 'xlsx', 'csv'];
        if (!validFormats.includes(safeFormat)) {
            showToast('Formato de exportación no soportado', 'error');
            return;
        }

        const table = options.tableElement || document.querySelector('.content-area table') || document.querySelector('table');
        if (!table) {
            showToast('No se encontró una tabla para exportar', 'warning');
            return;
        }

        let title = options.title || document.querySelector('.content-area h4')?.textContent?.trim() || document.title.replace(/Transalca\s*Admin\s*\|\s*/i, '').trim() || 'Reporte';
        let headers = options.headers || [];
        let rows = options.rows || [];

        const paginator = table._paginator || table.querySelector('tbody')?._paginator || window.paginator || window.allPaginator || window.promoPaginator || window.cardsPaginator || window.pendingPaginator || window._lastActiveTablePaginator;

        if (headers.length === 0 && rows.length === 0) {
            if (paginator && typeof paginator.getExportData === 'function' && paginator.allData && paginator.allData.length > 0) {
                const exportData = paginator.getExportData();
                headers = exportData.headers;
                rows = exportData.rows;
            } else {
                const ths = Array.from(table.querySelectorAll('thead th'));
                const validColIndices = [];
                const ignoredHeaders = ['acciones', 'accion', 'opciones', 'opcion', 'foto', 'imagen', 'img', 'qr'];

                ths.forEach((th, idx) => {
                    const text = th.textContent.trim();
                    const lower = text.toLowerCase();
                    if (ignoredHeaders.includes(lower) || !text) return;
                    validColIndices.push(idx);
                    headers.push(text);
                });

                if (validColIndices.length === 0) {
                    ths.forEach((th, idx) => {
                        validColIndices.push(idx);
                        headers.push(th.textContent.trim() || `Columna ${idx + 1}`);
                    });
                }

                const domRows = Array.from(table.querySelectorAll('tbody tr'));
                domRows.forEach(tr => {
                    if (tr.style.display === 'none' || tr.querySelector('.empty-state') || tr.classList.contains('empty-row') || tr.textContent.includes('No se encontraron') || tr.textContent.includes('Sin registros')) return;
                    const tds = Array.from(tr.children);
                    const rowData = validColIndices.map(colIdx => {
                        const cell = tds[colIdx];
                        return extractCleanCellText(cell, cell);
                    });
                    rows.push(rowData);
                });
            }
        }

        if (rows.length === 0) {
            showToast('No hay datos en la tabla para exportar', 'warning');
            return;
        }

        const isPdf = safeFormat === 'pdf';
        const isExcel = safeFormat === 'excel' || safeFormat === 'xlsx' || safeFormat.includes('xls');
        const ext = isPdf ? 'pdf' : (isExcel ? 'xlsx' : 'csv');
        const formatLabel = isPdf ? 'PDF' : (isExcel ? 'Excel' : 'CSV');
        const backendFormat = isPdf ? 'pdf' : (isExcel ? 'excel' : 'csv');

        const cleanTitle = title.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
        const filename = `reporte_${cleanTitle}_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}`;

        const res = await fetch('/api/reports/export-table', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: title,
                headers: headers,
                rows: rows,
                format: backendFormat,
                filename: filename
            })
        });

        if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            showToast(errData.message || 'Error al exportar el reporte', 'error');
            return;
        }

        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `${filename}.${ext}`;
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {
            window.URL.revokeObjectURL(url);
            a.remove();
        }, 1000);

        showToast(`Reporte ${formatLabel} descargado exitosamente`, 'success');
    } catch (e) {
        console.error('Error exportando reporte de módulo:', e);
        showToast('Error al generar el reporte', 'error');
    }
}

function exportTableData(format, customOptions) {
    return exportCurrentModuleTable(format, customOptions);
}

function installListSearches(root = document) {
    const scope = root instanceof Element ? root : document;
    const tables = Array.from(scope.querySelectorAll('.content-area table'));
    tables.forEach((table, index) => {
        if (table.dataset.autoSearchReady === '1' || table.dataset.noAutoSearch === '1' || table.closest('.modal')) return;
        const contentArea = table.closest('.content-area');
        const card = table.closest('.card') || table.parentElement;
        if (!contentArea || !card || card.querySelector('.auto-table-search-wrap')) return;
        const manualSearch = card.querySelector('input[id*="search" i], input[name*="search" i], .table-search-input, [data-table-search]') || card.previousElementSibling?.querySelector?.('input[id*="search" i], input[name*="search" i], .table-search-input, [data-table-search]');
        if (manualSearch) {
            table.dataset.autoSearchReady = '1';
            return;
        }
        const wrap = document.createElement('div');
        wrap.className = 'auto-table-search-wrap d-flex justify-content-end mb-3';
        const input = document.createElement('input');
        input.type = 'search';
        input.className = 'form-control auto-table-search';
        input.placeholder = 'Buscar...';
        input.setAttribute('aria-label', 'Buscar en la lista');
        input.dataset.tableSearch = `auto-${index}`;
        wrap.appendChild(input);
        card.parentNode.insertBefore(wrap, card);
        input.addEventListener('input', () => {
            if (table.paginator) {
                table.paginator.currentPage = 1;
                table.paginator.apply();
                return;
            }
            const term = input.value.trim().toLowerCase();
            table.querySelectorAll('tbody tr').forEach(row => {
                if (row.querySelector('.empty-state')) return;
                row.style.display = !term || row.textContent.toLowerCase().includes(term) ? '' : 'none';
            });
        });
        table.dataset.autoSearchReady = '1';
    });
}

function isNoisyMutationNode(node) {
    if (!node || node.nodeType !== 1) return false;
    return !!node.closest?.('.select2-container, .select2-dropdown, .toast-container, .dropdown-menu');
}

function mutationNeedsEnhancement(mutation) {
    if (isNoisyMutationNode(mutation.target)) return false;
    if (mutation.target?.matches?.('select.form-select')) return true;
    if (mutation.target?.closest?.('select.form-select')) return true;
    for (const node of mutation.addedNodes || []) {
        if (node.nodeType !== 1 || isNoisyMutationNode(node)) continue;
        if (node.matches?.('select.form-select, .modal, table, button.btn, a.btn, [data-usd-price], [data-currency-toggle-label]')) return true;
        if (node.querySelector?.('select.form-select, .modal, table, button.btn, a.btn, [data-usd-price], [data-currency-toggle-label]')) return true;
    }
    return false;
}

function runDomEnhancements(root = document) {
    if (domEnhancementRunning) return;
    domEnhancementRunning = true;
    try {
        bindModalValidationReset();
        bindModalDismissReasons();
        bindReliableSidebarNavigation();
        bindInputGuards();
        bindGlobalSelectGuards();
        setupImageRemovers(root);
        renderDynamicSidebar();
        enhanceSearchableSelects(root);
        installListSearches(root);
        hydrateDualPrices(root);
        normalizeActionButtons(root);
        snapshotActionButtons(root);
        applyAdminDocumentTitle();
        initAdminNavbar();
        initAdminSidebar();
        ensureResponsiveTables(root);


        const sidebar = document.getElementById('adminSidebar');
        if (sidebar) {
            bindSidebarEvents(sidebar);
            if (!sidebar.dataset.scrollRestored) {
                sidebar.dataset.scrollRestored = '1';
                restoreSidebarScrollSync(sidebar);
            }
        }
    } finally {
        domEnhancementRunning = false;
    }
}

function scheduleDomEnhancements(root = document) {
    clearTimeout(domEnhancementTimer);
    domEnhancementTimer = setTimeout(() => runDomEnhancements(root), 120);
}

function getSelectedCurrency() {
    const currency = (localStorage.getItem('transalca_currency') || 'USD').toUpperCase();
    return currency === 'VES' ? 'VES' : 'USD';
}

async function setSelectedCurrency(currency) {
    const nextCurrency = currency === 'VES' ? 'VES' : 'USD';
    localStorage.setItem('transalca_currency', nextCurrency);
    updateCurrencyMenuLabel();
    hydrateDualPrices();
    if (nextCurrency === 'VES') await loadExchangeRatesCached(true);
    hydrateDualPrices();
    updateCurrencyMenuLabel();
    if (nextCurrency === 'VES' && !convertUsdToBs(1)) {
        showToast('No se pudo calcular el precio en Bs. Verifique las tasas BCV y USDT.', 'warning');
    }
}

function toggleCurrency() {
    setSelectedCurrency(getSelectedCurrency() === 'USD' ? 'VES' : 'USD');
}

function updateCurrencyMenuLabel() {
    const currency = getSelectedCurrency();
    document.querySelectorAll('[data-currency-toggle-label]').forEach(el => {
        el.textContent = currency === 'USD' ? 'Ver precios en bolívares' : 'Ver precios en dólares';
    });
}

function formatUsdBs(amount) {
    const usd = parseFloat(amount || 0);
    if (getSelectedCurrency() === 'VES') {
        const bs = convertUsdToBs(usd);
        return bs ? `Bs. ${formatCurrency(bs)}` : `$${formatCurrency(usd)}`;
    }
    return `$${formatCurrency(usd)}`;
}

function convertUsdToBs(amount) {
    const rates = window.TransalcaRates || {};
    const bcv = parseFloat(rates.bcv || 0);
    const usdt = parseFloat(rates.usdt || 0);
    if (!bcv || !usdt) return 0;
    const precioDolar = (parseFloat(amount || 0) * usdt) / bcv;
    return precioDolar * bcv;
}

async function loadExchangeRatesCached(force = false) {
    const key = 'transalca_rates_cache_v1';
    const now = Date.now();
    try {
        const cached = JSON.parse(localStorage.getItem(key) || 'null');
        const expiresAt = Date.parse(cached?.expires_at || '');
        if (!force && cached && Number.isFinite(expiresAt) && expiresAt > now) {
            window.TransalcaRates = cached.data;
            return cached.data;
        }
    } catch (e) { }
    if (!force && ratesFetchPromise) return ratesFetchPromise;
    ratesFetchPromise = (async () => {
        try {
            const res = await fetch('/api/rates/', { credentials: 'same-origin' });
            const json = await res.json();
            const data = normalizeRatePayload(json);
            window.TransalcaRates = data;
            localStorage.setItem(key, JSON.stringify({ data, expires_at: new Date(Date.now() + 300000).toISOString() }));
            return data;
        } catch (e) {
            window.TransalcaRates = window.TransalcaRates || { bcv: 0, usdt: 0 };
            return window.TransalcaRates;
        } finally {
            ratesFetchPromise = null;
        }
    })();
    return ratesFetchPromise;
}

function normalizeRatePayload(json) {
    return {
        bcv: parseFloat(json?.data?.bcv?.usd || json?.data?.bcv?.monto || 0),
        usdt: parseFloat(json?.data?.binance?.usdt_ves || json?.data?.usdt?.monto || 0)
    };
}

function hydrateDualPrices(root = document) {
    root.querySelectorAll('[data-usd-price]').forEach(el => {
        el.textContent = formatUsdBs(el.dataset.usdPrice);
    });
    updateCurrencyMenuLabel();
}

function formatCurrency(amount) {
    return parseFloat(amount || 0).toLocaleString('es-VE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function parseServerDate(value) {
    if (!value) return null;
    if (value instanceof Date) return Number.isNaN(value.getTime()) ? null : value;
    const text = String(value).trim();
    const local = text.match(/^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?)?$/);
    if (local) {
        return new Date(Number(local[1]), Number(local[2]) - 1, Number(local[3]), Number(local[4] || 0), Number(local[5] || 0), Number(local[6] || 0));
    }
    const parsed = new Date(text);
    return Number.isNaN(parsed.getTime()) ? null : parsed;
}

function isDateOnlyValue(value) {
    return /^\d{4}-\d{2}-\d{2}$/.test(String(value || '').trim());
}

function formatDate(dateStr) {
    if (!dateStr) return 'N/A';
    const parsed = parseServerDate(dateStr);
    if (!parsed) return escapeHtml(String(dateStr));
    if (isDateOnlyValue(dateStr)) {
        return parsed.toLocaleDateString('es-VE', { day: '2-digit', month: '2-digit', year: 'numeric' });
    }
    return parsed.toLocaleDateString('es-VE', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
}

function statusBadge(estado) {
    const raw = String(estado ?? '').trim();
    const normalized = raw.toLowerCase();
    const label = raw || 'Inactivo';
    if (['al dia', 'al día'].includes(normalized)) {
        return '<span class="badge-status badge-active">Al día</span>';
    }
    if (estado === 1 || estado === true || ['activo', 'activa'].includes(normalized)) {
        return '<span class="badge-status badge-active">Activo</span>';
    }
    if (['aprobado', 'aprobada', 'pagado', 'pagada', 'verificado', 'verificada', 'completado', 'completada', 'entregado', 'entregada', 'recibido', 'recibida'].includes(normalized)) {
        return `<span class="badge-status badge-active">${escapeHtml(label)}</span>`;
    }
    if (['pendiente', 'procesando', 'enviado', 'enviada', 'abierto', 'abierta', 'media'].includes(normalized)) {
        return `<span class="badge-status badge-pending">${escapeHtml(label)}</span>`;
    }
    if (['credito_activo', 'credito activo', 'crédito activo'].includes(normalized)) {
        return '<span class="badge-status badge-pending">Crédito activo</span>';
    }
    if (['deudora', 'vencido', 'vencida'].includes(normalized)) {
        return `<span class="badge-status badge-inactive">${escapeHtml(label)}</span>`;
    }
    return `<span class="badge-status badge-inactive">${escapeHtml(label)}</span>`;
}

function getAdminModuleTitle() {
    const page = window.location.pathname.split('/').pop();
    const titles = {
        dashboard: 'Dashboard',
        clients: 'Gestionar Clientes',
        companies: 'Gestionar Empresas',
        products: 'Gestionar Productos',
        categories: 'Gestionar Categorías',
        brands: 'Gestionar Marcas',
        suppliers: 'Gestionar Proveedores',
        inventory: 'Gestionar Stock de producto',
        services: 'Gestionar Servicios',
        service_mechanics: 'Gestionar Servicio Mecánico',
        mechanics: 'Gestionar Mecánicos',
        orders_sales: 'Reporte Orden de Venta',
        credit: 'Gestionar Crédito',
        tickets: 'Gestionar Tickets de Soporte',
        payments: 'Gestionar Pagos',
        payment_methods: 'Gestionar Métodos de Pago',
        promotions: 'Gestionar Promociones',
        users: 'Gestionar Usuarios',
        roles: 'Gestionar Roles y Permisos',
        qr: 'Gestionar Códigos QR',
        reports: 'Reportes',
        report_stats: 'Reportes Estadísticos',
        tasas: 'Gestionar Tasa de Cambio',
        bitacora: 'Gestionar Bitácora',
        backup: 'Gestionar Respaldos',
        profile: 'Gestionar Mi Perfil',
        sucursales: 'Gestionar Sucursales',
        guide: 'Guía'
    };
    return titles[page] || 'Panel de Administración';
}

function applyAdminDocumentTitle() {
    const title = getAdminModuleTitle();
    document.title = `Transalca Admin | ${title}`;
    const titleEl = document.getElementById('pageTitle');
    if (titleEl) titleEl.textContent = title;
}

function normalizeActionButtons(root = document) {
    const scope = root instanceof Element ? root : document;
    scope.querySelectorAll('button.btn, a.btn').forEach(btn => {
        const text = (btn.textContent || '').trim().toLowerCase();
        const title = (btn.getAttribute('title') || '').trim().toLowerCase();
        const label = `${text} ${title}`;
        let action = '';
        if (label.includes('registrar')) action = 'register';
        else if (label.includes('modificar') || label.includes('editar')) action = 'edit';
        else if (label.includes('eliminar')) action = 'delete';
        if (!action) return;
        btn.classList.remove('btn-orange', 'btn-outline-orange', 'btn-warning', 'btn-outline-warning', 'btn-danger', 'btn-outline-danger', 'btn-success', 'btn-outline-success');
        const icon = btn.querySelector('i.bi');
        if (action === 'register') {
            btn.classList.add('btn-orange');
            if (icon) icon.className = 'bi bi-plus-lg me-2';
        } else if (action === 'edit') {
            btn.classList.add('btn-warning');
            if (icon) icon.className = 'bi bi-pencil-square';
        } else if (action === 'delete') {
            btn.classList.add('btn-danger');
            if (icon) icon.className = 'bi bi-trash';
        }
    });
}

const RECORD_TAMPER_MESSAGE = 'El registro seleccionado no es válido. Recargue la página e intente nuevamente.';
const _actionButtonOriginalOnclick = new WeakMap();

function snapshotActionButtons(root = document) {
    const scope = root instanceof Element ? root : document;
    const seal = el => {
        if (el && el.nodeType === 1 && el.hasAttribute('onclick') && !_actionButtonOriginalOnclick.has(el)) {
            _actionButtonOriginalOnclick.set(el, el.getAttribute('onclick'));
        }
    };
    seal(scope);
    scope.querySelectorAll('[onclick]').forEach(seal);
}

function isActionButtonTampered(el) {
    if (!el || !_actionButtonOriginalOnclick.has(el)) return false;
    return el.getAttribute('onclick') !== _actionButtonOriginalOnclick.get(el);
}

document.addEventListener('click', e => {
    const el = e.target.closest('[onclick]');
    if (el && isActionButtonTampered(el)) {
        e.preventDefault();
        e.stopImmediatePropagation();
        showToast(RECORD_TAMPER_MESSAGE, 'error');
    }
}, true);

function toggleAdminSidebar(forceOpen) {
    const sidebar = document.getElementById('adminSidebar');
    if (!sidebar) return;
    const shouldOpen = typeof forceOpen === 'boolean'
        ? forceOpen
        : !sidebar.classList.contains('show');

    sidebar.classList.toggle('show', shouldOpen);
    document.body.classList.toggle('sidebar-open', shouldOpen);

    let backdrop = document.getElementById('sidebarBackdrop');
    if (shouldOpen) {
        if (!backdrop) {
            backdrop = document.createElement('div');
            backdrop.id = 'sidebarBackdrop';
            backdrop.className = 'sidebar-backdrop';
            document.body.appendChild(backdrop);
        }
        void backdrop.offsetWidth;
        backdrop.classList.add('show');
    } else if (backdrop) {
        backdrop.classList.remove('show');
    }
}

function closeAdminSidebar() {
    toggleAdminSidebar(false);
}

function initAdminSidebar() {
    if (document.body.dataset.adminSidebarInit === '1') return;
    document.body.dataset.adminSidebarInit = '1';

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeAdminSidebar();
        }
    });

    window.addEventListener('resize', () => {
        if (window.innerWidth > 768) {
            closeAdminSidebar();
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    installAdminComponentLoadInterceptor();
    hydrateAdminLayoutSync();
    installSweetAlertDefaults();
    cleanupUiLocks();
    applyAdminDocumentTitle();
    const sidebar = document.getElementById('adminSidebar');
    if (sidebar) {
        markActiveSidebarLink(sidebar);
    }
    initAdminSidebar();
    runDomEnhancements();
    loadExchangeRatesCached().then(() => hydrateDualPrices());
    const observer = new MutationObserver(mutations => {
        if (mutations.some(mutationNeedsEnhancement)) {
            scheduleDomEnhancements();
        }
    });
    observer.observe(document.body, { childList: true, subtree: true });
    setInterval(cleanupUiLocks, 5000);
    if (document.getElementById('sidebarContainer')) {
        startAdminValidationPolling();
    }
});

document.addEventListener('click', async (e) => {
    const sidebarToggle = e.target.closest('#toggleSidebar, .sidebar-toggle, [data-toggle="sidebar"]');
    if (sidebarToggle) {
        e.preventDefault();
        e.stopPropagation();
        toggleAdminSidebar();
        return;
    }

    const sidebarClose = e.target.closest('#closeSidebar, .btn-close-sidebar');
    if (sidebarClose) {
        e.preventDefault();
        e.stopPropagation();
        closeAdminSidebar();
        return;
    }

    const sidebarBackdrop = e.target.closest('#sidebarBackdrop, .sidebar-backdrop');
    if (sidebarBackdrop) {
        e.preventDefault();
        e.stopPropagation();
        closeAdminSidebar();
        return;
    }

    const openSidebar = document.getElementById('adminSidebar');
    if (openSidebar && openSidebar.classList.contains('show')) {
        if (!e.target.closest('#adminSidebar, #toggleSidebar, .sidebar-toggle, [data-toggle="sidebar"]')) {
            closeAdminSidebar();
        }
    }

    const closeToast = e.target.closest('.close-toast, .toast-close');
    if (closeToast) {
        e.preventDefault();
        e.stopPropagation();
        dismissToast(closeToast.closest('.toast-custom'));
        return;
    }
    const currencyToggle = e.target.closest('[data-currency-toggle]');
    if (currencyToggle) {
        e.preventDefault();
        toggleCurrency();
        return;
    }
    const adminNotificationsReadAll = e.target.closest('[data-admin-notifications-read-all]');
    if (adminNotificationsReadAll) {
        e.preventDefault();
        markAllRead();
        return;
    }
    const adminNotification = e.target.closest('[data-admin-notification-id]');
    if (adminNotification) {
        e.preventDefault();
        const id = Number(adminNotification.dataset.adminNotificationId || 0);
        if (id) markRead(id);
        return;
    }
    const logoutTarget = e.target.closest('#btnLogout, #navLogout');
    if (logoutTarget) {
        e.preventDefault();
        try {
            sessionStorage.removeItem(ADMIN_SIDEBAR_CACHE_KEY);
            sessionStorage.removeItem(ADMIN_SESSION_CACHE_KEY);
            sessionStorage.removeItem(ADMIN_NOTIF_CACHE_KEY);
            sessionStorage.removeItem('transalca_client_session_cache_v1');
        } catch (err) { }
        await fetch('/auth/logout', { method: 'POST', credentials: 'same-origin' });
        window.location.href = '/auth/login';
    }
}, true);

function applyNavUserToDom(u) {
    if (!u) return;
    const nameEl = document.getElementById('navUserName');
    if (nameEl) nameEl.textContent = `${u.nombre || ''} ${u.apellido || ''}`.trim();
    const photoEl = document.getElementById('navUserPhoto');
    if (photoEl) photoEl.src = `/public/assets/profile_pics/${u.foto || 'default.png'}`;
    applyAdminDocumentTitle();
}

async function loadNavSession(force = false) {
    if (adminSessionCache) {
        applyNavUserToDom(adminSessionCache);
        if (!force && adminSessionCache._ts && (Date.now() - adminSessionCache._ts < 120000)) {
            return;
        }
    }
    try {
        const res = await fetch('/auth/session', { credentials: 'same-origin' });
        const data = await res.json();
        if (data.status === 'success' && data.user) {
            const u = { ...data.user, _ts: Date.now() };
            adminSessionCache = u;
            try {
                sessionStorage.setItem(ADMIN_SESSION_CACHE_KEY, JSON.stringify(u));
            } catch (err) { }
            applyNavUserToDom(u);
        }
    } catch (e) { }
}

function initAdminNavbar() {
    const notifList = document.getElementById('notifList');
    if (!notifList) return;
    const navbar = notifList.closest('nav');
    if (navbar?.dataset.adminNavbarReady === '1') return;
    if (navbar) navbar.dataset.adminNavbarReady = '1';
    loadNavSession();
    loadAdminRates();
    loadNotifications();
    if (!adminNotificationsInterval) {
        adminNotificationsInterval = setInterval(() => {
            if (document.getElementById('notifList')) loadNotifications(true);
        }, 30000);
    }
}

async function loadAdminRates() {
    try {
        const data = await loadExchangeRatesCached();
        const bcv = parseFloat(data?.bcv || 0);
        const bcvEl = document.getElementById('rateBcvAdmin');
        if (bcvEl) bcvEl.textContent = bcv > 0 ? bcv.toFixed(2) : 'N/D';
    } catch (e) { }
}

function renderAdminNotificationsDom(list) {
    const safeList = Array.isArray(list) ? list : [];
    const unread = safeList.filter(n => !n.leida).length;
    const badge = document.getElementById('notifBadge');
    if (badge) {
        badge.textContent = unread;
        badge.style.display = unread > 0 ? '' : 'none';
    }
    const container = document.getElementById('notifList');
    if (!container) return;
    if (safeList.length === 0) {
        container.innerHTML = '<div class="text-center text-muted py-3" style="font-size:0.8rem;">Sin notificaciones</div>';
        return;
    }
    container.innerHTML = safeList.slice(0, 8).map(n => {
        const icons = { mantenimiento: 'bi-wrench', aceite: 'bi-droplet', ticket: 'bi-ticket', promocion: 'bi-gift', sistema: 'bi-gear', combustible: 'bi-fuel-pump', filtro: 'bi-filter', refrigerante: 'bi-snow', caucho: 'bi-circle' };
        const icon = icons[n.tipo] || 'bi-bell';
        const bg = n.leida ? '' : 'background:rgba(var(--bs-primary-rgb),0.05);';
        const title = escapeHtml(n.titulo || n.mensaje || 'Notificacion');
        const message = escapeHtml(n.mensaje ? String(n.mensaje).substring(0, 60) : '');
        const created = escapeHtml(n.created_at || '');
        return `<div class="px-3 py-2 border-bottom" style="font-size:0.8rem;cursor:pointer;${bg}" data-admin-notification-id="${Number(n.id) || 0}"><div class="d-flex gap-2"><i class="bi ${icon}" style="color:var(--primary);font-size:0.95rem;margin-top:2px;"></i><div><div style="font-weight:${n.leida ? '400' : '600'};">${title}</div><div class="text-muted" style="font-size:0.7rem;">${message}</div><div class="text-muted" style="font-size:0.65rem;">${created}</div></div></div></div>`;
    }).join('');
}

async function loadNotifications(force = false) {
    if (!force) {
        try {
            const cached = JSON.parse(sessionStorage.getItem(ADMIN_NOTIF_CACHE_KEY) || 'null');
            if (cached && Array.isArray(cached.list)) {
                renderAdminNotificationsDom(cached.list);
                if (cached.ts && (Date.now() - cached.ts < 30000)) {
                    return;
                }
            }
        } catch (e) { }
    }
    try {
        const res = await fetch('/api/notifications/', { credentials: 'same-origin' });
        const data = await res.json();
        if (data.status !== 'success') return;
        const list = data.data || [];
        try {
            sessionStorage.setItem(ADMIN_NOTIF_CACHE_KEY, JSON.stringify({ list, ts: Date.now() }));
        } catch (e) { }
        renderAdminNotificationsDom(list);
    } catch (e) { }
}

async function markRead(id) {
    try {
        await fetch(`/api/notifications/${id}/read`, { method: 'PUT', credentials: 'same-origin' });
        loadNotifications(true);
    } catch (e) { }
}

async function markAllRead() {
    try {
        await fetch('/api/notifications/read-all', { method: 'PUT', credentials: 'same-origin' });
        loadNotifications(true);
    } catch (e) { }
}

const SHOWN_VALIDATIONS_KEY = 'transalca_shown_validation_requests';
const shownValidationRequestIds = new Set();

function loadShownValidationRequestIds() {
    try {
        const stored = JSON.parse(sessionStorage.getItem(SHOWN_VALIDATIONS_KEY) || '[]');
        if (Array.isArray(stored)) stored.forEach(id => shownValidationRequestIds.add(Number(id)));
    } catch (e) { }
}

loadShownValidationRequestIds();

function getShownValidationRequestIds() {
    return shownValidationRequestIds;
}

function markValidationRequestIdAsShown(id) {
    shownValidationRequestIds.add(Number(id));
    try {
        sessionStorage.setItem(SHOWN_VALIDATIONS_KEY, JSON.stringify(Array.from(shownValidationRequestIds).slice(-200)));
    } catch (e) { }
}

function markValidationAlertSeen(id) {
    fetch('/api/scanner/alerta-vista', {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ solicitud_id: id })
    }).catch(() => { });
}

async function canReviewPayments() {
    try {
        const user = await getAdminSessionForPermissions();
        if (!user) return false;
        if ((user.roles || []).includes('Administrador')) return true;
        return Boolean(((user.permisos || {}).pagos || {}).leer);
    } catch (e) {
        return false;
    }
}

async function startAdminValidationPolling() {
    if (!(await canReviewPayments())) return;
    if (typeof Swal === 'undefined') {
        const nonce = getCspNonce();
        let link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = '/public/sweetalert2/sweetalert2.min.css';
        if (nonce) link.nonce = nonce;
        document.head.appendChild(link);

        let script = document.createElement('script');
        script.src = '/public/sweetalert2/sweetalert2.all.min.js';
        if (nonce) script.nonce = nonce;
        document.head.appendChild(script);
    }

    setInterval(pollPendingValidations, 10000);
    setTimeout(pollPendingValidations, 2500);
}

async function pollPendingValidations() {
    if (typeof Swal === 'undefined') return;
    try {
        const res = await fetch('/api/scanner/solicitudes-pendientes', { credentials: 'same-origin' });
        const data = await res.json();
        if (data.status === 'success' && data.data && data.data.length > 0) {
            const shownIds = getShownValidationRequestIds();
            const pending = data.data.find(r => !shownIds.has(Number(r.id)));
            if (pending && !(typeof Swal.isVisible === 'function' && Swal.isVisible()) && !document.querySelector('.modal.show')) {
                showValidationAlert(pending);
            }
        }
    } catch (e) {
        console.error('Error polling validations:', e);
    }
}

function showValidationAlert(req) {
    markValidationRequestIdAsShown(req.id);

    const title = req.tipo === 'validar_pago' ? 'Solicitud de Validación de Pago' : 'Escaneo de Factura Pagada';
    let timerInterval;
    Swal.fire({
        title: title,
        html: `
            <p>Hay una solicitud pendiente de validación:</p>
            <div class="text-start border rounded p-2 bg-light small mb-3">
                <strong>Cliente:</strong> ${escapeHtml(req.cliente_nombre)}<br>
                <strong>Teléfono:</strong> ${escapeHtml(req.cliente_telefono || 'N/A')}<br>
                <strong>Pedido:</strong> #${Number(req.orden_venta_id) || 0}<br>
                <strong>Monto Total:</strong> $${Number(req.total || 0).toFixed(2)} (${escapeHtml(req.metodo_pago || '')})<br>
                <strong>Tipo:</strong> ${req.tipo === 'validar_pago' ? 'Validar Pago' : 'Factura'}
            </div>
            <p class="text-muted small">Cerrando automáticamente en <b>180</b> segundos...</p>
        `,
        icon: 'info',
        showCancelButton: true,
        confirmButtonText: 'Ver Datos',
        cancelButtonText: 'No ver / Rechazar',
        confirmButtonColor: '#28a745',
        cancelButtonColor: '#dc3545',
        timer: 180000,
        timerProgressBar: true,
        didOpen: () => {
            const content = Swal.getHtmlContainer();
            const b = content.querySelector('b');
            timerInterval = setInterval(() => {
                if (b) {
                    b.textContent = Math.ceil(Swal.getTimerLeft() / 1000);
                }
            }, 1000);
        },
        willClose: () => {
            clearInterval(timerInterval);
        }
    }).then((result) => {
        markValidationAlertSeen(req.id);
        if (result.isConfirmed) {
            openAdminValidationDetailsModal(req);
        }
    });
}

function openAdminValidationDetailsModal(req) {
    const orderCurrency = (req.moneda || 'usd').toLowerCase();
    const symbol = orderCurrency === 'bs' ? 'Bs. ' : '$';

    const detailsRows = (req.detalles || []).map(d => `
        <tr>
            <td style="padding:4px 8px; text-align:left;">${escapeHtml(d.item_nombre || '-')}</td>
            <td style="padding:4px 8px;">${d.cantidad || 0}</td>
            <td style="padding:4px 8px; text-align:right;">${symbol}${parseFloat(d.precio_unitario || 0).toFixed(2)}</td>
            <td style="padding:4px 8px; text-align:right;">${symbol}${parseFloat(d.subtotal || 0).toFixed(2)}</td>
        </tr>
    `).join('');

    let comprobanteHtml = '';
    if (req.comprobante_img) {
        comprobanteHtml = `
            <div class="mt-3 text-start">
                <strong>Comprobante de Pago:</strong><br>
                <img src="/public/assets/comprobantes/${escapeHtml(req.comprobante_img)}"
                     class="img-fluid rounded border mt-2"
                     style="max-height: 240px; width: 100%; object-fit: contain;"
                     alt="Comprobante">
            </div>
        `;
    }

    const isAlreadyApproved = ['aprobada', 'aprobado', 'verificado', 'verificada', 'pagado', 'pagada'].includes(String(req.estado_orden || '').toLowerCase());

    Swal.fire({
        title: `Detalle de Validación - Pedido #${req.orden_venta_id}`,
        width: '600px',
        html: `
            <div class="text-start" style="font-size: 0.85rem;">
                <div class="row g-2 mb-3">
                    <div class="col-6"><strong>Cliente:</strong> ${escapeHtml(req.cliente_nombre)}</div>
                    <div class="col-6"><strong>Cédula:</strong> ${escapeHtml(req.cliente_cedula)}</div>
                    <div class="col-6"><strong>Email:</strong> ${escapeHtml(req.cliente_email || '-')}</div>
                    <div class="col-6"><strong>Teléfono:</strong> ${escapeHtml(req.cliente_telefono || '-')}</div>
                    <div class="col-6"><strong>Método Pago:</strong> ${escapeHtml(req.metodo_pago)}</div>
                    <div class="col-6"><strong>Estado:</strong> ${escapeHtml(req.estado_orden)}</div>
                </div>

                <h6 class="fw-bold border-bottom pb-1">Productos / Servicios</h6>
                <table style="width:100%; font-size: 0.8rem; border-collapse: collapse;" class="table table-sm mb-3">
                    <thead>
                        <tr style="background:#f1f5f9;">
                            <th style="padding:4px 8px; text-align:left;">Item</th>
                            <th style="padding:4px 8px;">Cant</th>
                            <th style="padding:4px 8px; text-align:right;">Precio</th>
                            <th style="padding:4px 8px; text-align:right;">Subtotal</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${detailsRows || '<tr><td colspan="4" class="text-center text-muted">Sin detalles</td></tr>'}
                    </tbody>
                </table>

                <div class="d-flex justify-content-between align-items-center">
                    <strong>Total del Pedido:</strong>
                    <span class="fs-5 fw-bold" style="color: #e95d0f;">${symbol}${parseFloat(req.total).toFixed(2)}</span>
                </div>

                ${comprobanteHtml}
            </div>
        `,
        showDenyButton: !isAlreadyApproved,
        showConfirmButton: !isAlreadyApproved,
        showCancelButton: true,
        confirmButtonText: '<i class="bi bi-check-lg me-1"></i>Validar',
        denyButtonText: '<i class="bi bi-x-lg me-1"></i>Rechazar',
        cancelButtonText: 'Cerrar',
        confirmButtonColor: '#28a745',
        denyButtonColor: '#dc3545',
        cancelButtonColor: '#6c757d'
    }).then((result) => {
        if (!isAlreadyApproved) {
            if (result.isConfirmed) {
                respondToValidationRequest(req.id, 'aprobar');
            } else if (result.isDenied) {
                respondToValidationRequest(req.id, 'rechazar');
            }
        }
    });
}

async function respondToValidationRequest(reqId, responseType) {
    try {
        const res = await fetch('/api/scanner/responder-validacion', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                solicitud_id: reqId,
                respuesta: responseType
            }),
            credentials: 'same-origin'
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast(data.message, 'success');
            if (typeof loadData === 'function') loadData();
        } else {
            showToast(data.message || 'Error al guardar respuesta', 'error');
        }
    } catch (e) {
        showToast('Error de conexión', 'error');
    }
}

function sidebarCrearRespaldo(event) {
    event.preventDefault();
    confirmAction('¿Crear un respaldo de la base de datos ahora?', () => {
        showToast('Creando respaldo...', 'info');
        apiCall('/api/backup/create', 'POST').then(res => {
            if (res.status === 'error') return showToast(res.message, 'error');
            showToast(res.message || 'Respaldo creado exitosamente', 'success');
            if (document.getElementById('backupBody') && typeof loadData === 'function') loadData();
        });
    }, { type: 'question', confirmText: 'Crear respaldo' });
}

function sidebarRestaurarUltimoRespaldo(event) {
    event.preventDefault();
    confirmAction('Se restaurará el ÚLTIMO respaldo disponible y se reemplazarán los datos actuales de la base de datos. Antes de continuar se creará un respaldo de seguridad del estado actual. ¿Desea continuar?', () => {
        showToast('Restaurando último respaldo...', 'info');
        apiCall('/api/backup/restore-latest', 'POST').then(res => {
            if (res.status === 'error') return showToast(res.message, 'error');
            showToast(res.message || 'Respaldo restaurado correctamente', 'success');
            if (document.getElementById('backupBody') && typeof loadData === 'function') loadData();
        });
    }, { type: 'warning', confirmText: 'Restaurar', confirmColor: '#dc3545' });
}

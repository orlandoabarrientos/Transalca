$(document).ready(function() {
    $('#sidebarContainer').load('/components/admin_sidebar.html', () => {
        document.querySelector('[data-page="dashboard"]')?.classList.add('active');
    });
    $('#navbarContainer').load('/components/admin_navbar.html');
    loadDashboard();
});

async function canViewDashboardStats() {
    try {
        const user = await getAdminSessionForPermissions();
        if (!user) return false;
        if ((user.roles || []).includes('Administrador')) return true;
        const permisos = user.permisos || {};
        return ['reportes', 'reportes_estadisticos', 'dashboard'].some(modulo => Boolean((permisos[modulo] || {}).leer));
    } catch (e) {
        return false;
    }
}

function showDashboardStatsUnavailable() {
    ['totalProducts', 'totalOrders', 'totalClients', 'pendingPayments'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.textContent = '—';
    });
    const tbody = document.getElementById('recentOrders');
    if (tbody) tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-3">Su rol no tiene permiso para ver los indicadores de ventas.</td></tr>';
}

async function loadDashboard() {
    if (await canViewDashboardStats()) {
        await loadDashboardStats();
    } else {
        showDashboardStatsUnavailable();
    }
    await loadDashboardBranches();
}

async function loadDashboardStats() {
    try {
        const res = await apiCall('/api/reports/dashboard');
        if (res.data) {
            document.getElementById('totalProducts').textContent = res.data.total_products || 0;
            document.getElementById('totalOrders').textContent = res.data.total_orders || 0;
            document.getElementById('totalClients').textContent = res.data.total_clients || 0;
            document.getElementById('pendingPayments').textContent = res.data.pending_payments || 0;
        } else if (res.status === 'error') {
            showDashboardStatsUnavailable();
            return;
        }
    } catch(e) {}

    try {
        const res = await apiCall('/api/reports/recent-orders?limit=5');
        const tbody = document.getElementById('recentOrders');
        if (res.data?.length) {
            tbody.innerHTML = '';
            res.data.forEach(o => {
                const st = String(o.estado || '').toLowerCase();
                const badge = ['aprobado', 'aprobada', 'pagado', 'pagada', 'verificado', 'verificada', 'entregado', 'entregada'].includes(st) ? 'badge-active' : st === 'pendiente' ? 'badge-pending' : 'badge-inactive';
                tbody.innerHTML += `<tr><td>#${Number(o.id) || 0}</td><td>${escapeHtml(o.cliente_nombre || 'N/A')}</td><td data-usd-price="${Number(o.total) || 0}">${formatUsdBs(o.total)}</td><td><span class="badge-status ${badge}">${escapeHtml(o.estado || '')}</span></td><td>${formatDate(o.fecha)}</td></tr>`;
            });
        }
    } catch(e) {}
}

async function loadDashboardBranches() {
    try {
        const res = await apiCall('/api/sucursales/active');
        const list = document.getElementById('branchList');
        if (res.data?.length) {
            list.innerHTML = '';
            res.data.forEach(s => {
                list.innerHTML += `<div class="d-flex align-items-center gap-2 mb-2 p-2 rounded" style="background:var(--primary-soft);">
                    <i class="bi bi-geo-alt-fill" style="color:var(--primary);"></i>
                    <div><strong style="font-size:0.85rem;">${escapeHtml(s.nombre || '')}</strong><br><small class="text-muted">${escapeHtml(s.direccion || '')}</small></div>
                </div>`;
            });
        } else {
            list.innerHTML = '<p class="text-muted text-center mb-0">No hay sucursales activas</p>';
        }
    } catch(e) {}
}

$(document).ready(function () {
            $('#navbarContainer').load('/components/client_navbar.html', () => checkSession());
            $('#footerContainer').load('/components/client_footer.html');

            const urlParams = new URLSearchParams(window.location.search);
            if (urlParams.get('validar_pago_qr')) {
                showToast('Escaneo de Validar Pago detectado. Seleccione su pedido y haga clic en \"Validar por QR\" para completar su solicitud.', 'info');
                const newUrl = window.location.pathname;
                window.history.replaceState({}, document.title, newUrl);
            }

            $.get('/api/orders/my-orders', function (r) {
                var html = '';
                if (!r.data || r.data.length === 0) {
                    html = '<div class="text-center py-5 text-muted"><i class="bi bi-bag-x fs-1"></i><p>No tienes pedidos aún</p><a href="/client/catalog" class="btn btn-primary-custom">Ir al Catálogo</a></div>';
                } else {
                    r.data.forEach(function (o) {
                        var state = String(o.estado || '').toLowerCase();
                        var approved = ['aprobada', 'aprobado', 'verificado', 'verificada', 'pagado', 'pagada'].includes(state);
                        var rejected = ['rechazada', 'rechazado'].includes(state);
                        var orderStateClass = approved ? 'order-card-approved' : rejected ? 'order-card-rejected' : state === 'pendiente' ? 'order-card-pending' : '';
                        var badge = approved ? 'badge-active' : state === 'pendiente' ? 'badge-pending' : 'badge-inactive';
                        var icon = approved ? 'bi-check-circle-fill text-success' : state === 'pendiente' ? 'bi-clock-fill text-warning' : 'bi-x-circle-fill text-danger';
                        var qrButton = approved ? '<button class="btn btn-sm btn-outline-orange" onclick="viewInvoiceQr(' + o.id + ', this)"><i class="bi bi-upc-scan me-1"></i>QR Factura</button>' : '';
                        
                        var validateQrButton = '';
                        if (approved || state === 'pendiente') {
                            validateQrButton = '<button class="btn btn-sm btn-outline-success" onclick="openScannerForOrder(' + o.id + ', false)"><i class="bi bi-camera me-1"></i>Validar por QR</button>';
                        }

                        var orderCurrency = (o.moneda || 'usd').toLowerCase();
                        var totalText = (orderCurrency === 'bs' ? 'Bs. ' : '$') + formatMoney(o.total);

                        html += '<div class="card-custom mb-3 order-card ' + orderStateClass + '"><div class="card-body"><div class="d-flex justify-content-between align-items-center"><div><h6 class="fw-bold mb-1">Pedido #' + o.id + '</h6><small class="text-muted">' + formatDateLocal(o.fecha) + ' | ' + (o.metodo_pago || '') + '</small></div><div class="text-end"><span class="badge-status ' + badge + '"><i class="bi ' + icon + ' me-1"></i>' + o.estado + '</span><h5 class="fw-bold mt-1" style="color:var(--highlight);">' + totalText + '</h5></div></div><div class="d-flex gap-2 mt-2"><button class="btn btn-sm btn-outline-primary" onclick="viewOrder(' + o.id + ', this)"><i class="bi bi-eye me-1"></i>Ver Detalle</button>' + qrButton + validateQrButton + '</div></div></div>';
                    });
                }
                $('#ordersList').html(html);
            }).fail(function () {
                $('#ordersList').html('<div class="text-center py-5 text-muted"><i class="bi bi-exclamation-triangle fs-1"></i><p>No se pudieron cargar los pedidos.</p></div>');
            });
            $('#orderSearch').on('input', function () {
                var term = this.value.trim().toLowerCase();
                document.querySelectorAll('.order-card').forEach(function (card) {
                    card.style.display = !term || card.textContent.toLowerCase().includes(term) ? '' : 'none';
                });
            });
        });
        function viewOrder(id, button) {
            setButtonLoading(button, true, 'Cargando...');
            $.get('/api/orders/' + id, function (r) {
                setButtonLoading(button, false);
                var d = r.data;
                var orderCurrency = (d.moneda || 'usd').toLowerCase();
                var symbol = orderCurrency === 'bs' ? 'Bs. ' : '$';
                var html = '<div class="mb-3"><strong>Estado:</strong> ' + d.estado + ' | <strong>Fecha:</strong> ' + formatDateLocal(d.fecha) + '</div><table class="table table-sm"><thead><tr><th>Item</th><th>Cantidad</th><th>Precio</th><th>Subtotal</th></tr></thead><tbody>';
                (d.detalles || []).forEach(function (dt) {
                    var itemName = dt.item_nombre || dt.nombre || '-';
                    var price = parseFloat(dt.precio_unitario || dt.precio || 0);
                    var subtotal = parseFloat(dt.subtotal || (dt.cantidad * price));
                    html += '<tr><td>' + escapeHtml(itemName) + '</td><td>' + (dt.cantidad || 0) + '</td><td>' + symbol + formatMoney(price) + '</td><td>' + symbol + formatMoney(subtotal) + '</td></tr>';
                });
                html += '</tbody></table>';
                if (d.comprobante && d.comprobante.imagen_url) {
                    html += '<div class="mt-3"><strong>Comprobante:</strong><br><img src="/public/assets/comprobantes/' + escapeHtml(d.comprobante.imagen_url) + '" class="img-fluid rounded border mt-2" style="max-height:260px;object-fit:contain;" alt="Comprobante"></div>';
                }
                html += '<h5 class="text-end">Total: ' + symbol + formatMoney(d.total) + '</h5>';
                $('#detailBody').html(html); new bootstrap.Modal(document.getElementById('detailModal')).show();
            }).fail(function () {
                setButtonLoading(button, false);
                showToast('No se pudo cargar el pedido', 'error');
            });
        }
        function viewInvoiceQr(orderId, button) {
            setButtonLoading(button, true, 'Cargando...');
            var img = document.getElementById('invoiceQrPreview');
            var loader = document.getElementById('invoiceQrLoader');
            if (loader) loader.style.display = '';
            img.style.display = 'none';
            img.src = '/api/scanner/invoice/' + orderId + '/image?t=' + new Date().getTime();
            img.onload = function () { if (loader) loader.style.display = 'none'; img.style.display = ''; setButtonLoading(button, false); };
            img.onerror = function () { if (loader) loader.style.display = 'none'; setButtonLoading(button, false); showToast('El QR de factura solo esta disponible cuando el pago esta aprobado.', 'warning'); };
            new bootstrap.Modal(document.getElementById('invoiceQrModal')).show();
        }
        function formatMoney(value) {
            return parseFloat(value || 0).toLocaleString('es-VE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        }
        function formatDateLocal(value) {
            if (!value) return '-';
            var parsed = typeof parseServerDate === 'function' ? parseServerDate(value) : new Date(value);
            return parsed ? parsed.toLocaleString('es-VE') : '';
        }

        let orderScannerInstance = null;
        let activeValidateOrderId = null;
        let activeValidateType = 'validar_pago';

        function openScannerForOrder(orderId, isApproved) {
            activeValidateOrderId = orderId;
            activeValidateType = isApproved ? 'factura' : 'validar_pago';
            new bootstrap.Modal(document.getElementById('orderScannerModal')).show();
            startOrderScanner();
        }

        async function startOrderScanner() {
            try {
                orderScannerInstance = new Html5Qrcode('orderQrReader');
                await orderScannerInstance.start(
                    { facingMode: 'environment' },
                    { fps: 10, qrbox: { width: 220, height: 220 } },
                    async (decodedText) => {
                        await stopOrderScanner();
                        bootstrap.Modal.getInstance(document.getElementById('orderScannerModal')).hide();
                        sendValidationRequest(decodedText);
                    },
                    () => { }
                );
            } catch (e) {
                showToast('No se pudo iniciar la cámara', 'error');
            }
        }

        async function stopOrderScanner() {
            if (orderScannerInstance) {
                try {
                    await orderScannerInstance.stop();
                    await orderScannerInstance.clear();
                } catch (e) {}
                orderScannerInstance = null;
            }
        }

        async function sendValidationRequest(qrRaw) {
            try {
                const res = await fetch('/api/scanner/scan', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ raw: qrRaw, source: 'client' }),
                    credentials: 'same-origin'
                });
                const data = await res.json();
                if (!res.ok || data.status === 'error') {
                    showToast(data.message || 'Código QR inválido para validación', 'error');
                    return;
                }
                
                const reqRes = await fetch('/api/scanner/solicitar-validacion', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        orden_id: activeValidateOrderId,
                        tipo: activeValidateType
                    }),
                    credentials: 'same-origin'
                });
                const reqData = await reqRes.json();
                if (!reqRes.ok || reqData.status === 'error') {
                    showToast(reqData.message || 'Error al enviar solicitud', 'error');
                    return;
                }
                showToast(reqData.message || 'Solicitud de validación enviada correctamente.', 'success');
            } catch (e) {
                showToast('Error de conexión al enviar validación', 'error');
            }
        }

import pytest


class TestReportesApi:

    def test_dashboard_y_ordenes_recientes(self, admin):
        dash = admin.get("/api/reports/dashboard")
        assert dash.status_code == 200
        assert isinstance(dash.json()["data"], dict)

        recent = admin.get("/api/reports/recent-orders", params={"limit": 5})
        assert recent.status_code == 200
        assert isinstance(recent.json()["data"], list)

    @pytest.mark.parametrize("report_type", ["sales", "payments", "inventory", "mechanics", "bitacora", "top_products"])
    def test_consulta_de_todos_los_tipos_de_reporte(self, admin, report_type):
        res = admin.get("/api/reports/query", params={"type": report_type})
        assert res.status_code == 200, res.text
        assert isinstance(res.json()["data"], list)

    def test_tipo_de_reporte_invalido_devuelve_400(self, admin):
        assert admin.get("/api/reports/query", params={"type": "inexistente"}).status_code == 400
        assert admin.get("/api/reports/export", params={"type": "inexistente", "format": "csv"}).status_code == 400
        assert admin.get("/api/reports/export", params={"type": "sales", "format": "docx"}).status_code == 400

    @pytest.mark.parametrize("fmt, mime, prefix", [
        ("csv", "text/csv", b""),
        ("excel", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", b"PK"),
        ("pdf", "application/pdf", b"%PDF"),
    ])
    def test_exportacion_reportes_csv_excel_y_pdf(self, admin, fmt, mime, prefix):
        res = admin.get("/api/reports/export", params={"type": "sales", "format": fmt})
        assert res.status_code == 200, res.text
        assert res.headers["Content-Type"].startswith(mime)
        assert len(res.content) > 0
        if prefix:
            assert res.content.startswith(prefix)

    @pytest.mark.parametrize("fmt, mime, prefix", [
        ("csv", "text/csv", b"Codigo,Nombre,Total"),
        ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", b"PK"),
        ("pdf", "application/pdf", b"%PDF"),
    ])
    def test_export_table_generico_y_validaciones(self, admin, fmt, mime, prefix):
        payload = {
            "title": "Tabla Backend",
            "headers": ["Codigo", "Nombre", "Total"],
            "rows": [["P-01", "Filtro Aceite", "$15.00"]],
            "format": fmt,
            "filename": "tabla_prueba",
        }
        res = admin.post("/api/reports/export-table", json=payload)
        assert res.status_code == 200, res.text
        assert res.headers["Content-Type"].startswith(mime)
        assert res.content.startswith(prefix)

    def test_export_table_datos_invalidos_y_autorizacion(self, admin, cliente_compartido, anon):
        assert admin.post("/api/reports/export-table", json={"headers": [], "rows": []}).status_code == 400
        assert admin.post("/api/reports/export-table", json={"headers": ["A"], "format": "xml"}).status_code == 400
        assert anon.get("/api/reports/dashboard").status_code == 401
        assert cliente_compartido.get("/api/reports/dashboard").status_code == 403
        assert cliente_compartido.get("/api/reports/query", params={"type": "sales"}).status_code == 403
        assert cliente_compartido.post("/api/reports/export-table", json={"headers": ["A"]}).status_code == 403

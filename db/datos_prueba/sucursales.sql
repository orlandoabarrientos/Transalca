SET @current_usuario_id = 1;

UPDATE sucursales SET nombre_sucursal = 'Transalca Principal', direccion_sucursal = 'Calle 42, Barquisimeto, Lara', telefono_sucursal = '04120583816', email_sucursal = 'principal@transalcagroup.com', estado = 1 WHERE id_sucursal = 1;
UPDATE sucursales SET nombre_sucursal = 'RT Tires Cabudare', direccion_sucursal = 'Av. La Mata con calle 1, Edif. Kairos, Cabudare, Lara', telefono_sucursal = '04245553904', email_sucursal = 'cabudare@transalcagroup.com', estado = 1 WHERE id_sucursal = 2;

INSERT INTO sucursales (id_sucursal, nombre_sucursal, direccion_sucursal, telefono_sucursal, email_sucursal, estado)
VALUES (3, 'Filtros Transalca', 'Av. Libertador con calle 42, Barquisimeto, Lara', '04120583816', 'filtros@transalcagroup.com', 1),
       (4, 'Transalca Accesorios', 'Calle 40 entre carreras 17 y 18, Barquisimeto, Lara', '04145001060', 'accesorios@transalcagroup.com', 1)
ON DUPLICATE KEY UPDATE nombre_sucursal = VALUES(nombre_sucursal), direccion_sucursal = VALUES(direccion_sucursal),
    telefono_sucursal = VALUES(telefono_sucursal), email_sucursal = VALUES(email_sucursal), estado = 1;

INSERT INTO stock (producto_codigo, sucursal_id, stock, stock_minimo, ubicacion_stock)
SELECT s.producto_codigo, 3, SUM(s.stock), MAX(s.stock_minimo), MAX(s.ubicacion_stock)
FROM stock s INNER JOIN productos p ON p.codigo = s.producto_codigo
WHERE p.categoria = 'Lubricantes' AND s.sucursal_id <> 3
GROUP BY s.producto_codigo
ON DUPLICATE KEY UPDATE stock = stock.stock + VALUES(stock);

DELETE s FROM stock s INNER JOIN productos p ON p.codigo = s.producto_codigo
WHERE p.categoria = 'Lubricantes' AND s.sucursal_id <> 3;

INSERT IGNORE INTO servicio_sucursal (servicio_id, sucursal_id, estado)
SELECT id_servicio, 3, 1 FROM servicios WHERE nombre_servicio LIKE 'Cambio De Aceite%';

UPDATE configuracion SET valor = 'Calle 42, Barquisimeto, Lara' WHERE clave = 'direccion_empresa';
UPDATE configuracion SET valor = '0412-0583816' WHERE clave = 'telefono_empresa';
UPDATE configuracion SET valor = 'de lunes a viernes de 8:30 a.m. a 5:30 p.m.' WHERE clave = 'horario_atencion';

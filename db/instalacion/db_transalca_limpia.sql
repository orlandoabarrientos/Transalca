
/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `bitacora_prediccion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `bitacora_prediccion` (
  `id_bitacora_prediccion` int(11) NOT NULL AUTO_INCREMENT,
  `vehiculo_placa` varchar(20) NOT NULL,
  `tipo_prediccion` varchar(50) NOT NULL,
  `referencia_detalle` varchar(255) DEFAULT NULL,
  `fecha_base` date DEFAULT NULL,
  `fecha_estimada` date NOT NULL,
  `base_calculo` varchar(255) DEFAULT NULL,
  `prioridad_prediccion` varchar(20) DEFAULT 'media',
  `estado` varchar(20) DEFAULT 'activa',
  `notificado` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_bitacora_prediccion`),
  UNIQUE KEY `uq_prediccion` (`vehiculo_placa`,`tipo_prediccion`),
  KEY `idx_prediccion_fecha` (`fecha_estimada`,`estado`),
  CONSTRAINT `fk_prediccion_vehiculo` FOREIGN KEY (`vehiculo_placa`) REFERENCES `vehiculos` (`placa_vehiculo`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `bitacora_prediccion` WRITE;
/*!40000 ALTER TABLE `bitacora_prediccion` DISABLE KEYS */;
/*!40000 ALTER TABLE `bitacora_prediccion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `bitacora_vehiculo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `bitacora_vehiculo` (
  `id_bitacora_vehiculo` int(11) NOT NULL AUTO_INCREMENT,
  `descripcion_bitacora` text DEFAULT NULL,
  `kilometraje` int(11) DEFAULT NULL,
  `aceite_usado` varchar(200) DEFAULT NULL,
  `filtros_usados` text DEFAULT NULL,
  `refrigerante_usado` varchar(200) DEFAULT NULL,
  `productos_usados` text DEFAULT NULL,
  `cauchos_usados` text DEFAULT NULL,
  `proximo_mantenimiento` text DEFAULT NULL,
  `observaciones_bitacora` text DEFAULT NULL,
  `fecha_bitacora` timestamp NOT NULL DEFAULT current_timestamp(),
  `vehiculo_placa` varchar(20) NOT NULL,
  `servicio_mecanico_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_bitacora_vehiculo`),
  KEY `idx_bitacora_vehiculo_fecha` (`vehiculo_placa`,`fecha_bitacora`),
  KEY `fk_bitacora_servicio_mecanico` (`servicio_mecanico_id`),
  CONSTRAINT `fk_bitacora_servicio_mecanico` FOREIGN KEY (`servicio_mecanico_id`) REFERENCES `servicio_mecanico` (`id_servicio_mecanico`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_bitacora_vehiculo` FOREIGN KEY (`vehiculo_placa`) REFERENCES `vehiculos` (`placa_vehiculo`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `bitacora_vehiculo` WRITE;
/*!40000 ALTER TABLE `bitacora_vehiculo` DISABLE KEYS */;
/*!40000 ALTER TABLE `bitacora_vehiculo` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_bitacora_vehiculo_insert` AFTER INSERT ON bitacora_vehiculo FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'VEHICULOS', CONCAT('Registro de servicio para placa: ', NEW.vehiculo_placa), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `carrito_compra`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `carrito_compra` (
  `id_carrito_compra` int(11) NOT NULL AUTO_INCREMENT,
  `cliente_cedula` varchar(20) NOT NULL,
  `producto_codigo` varchar(50) DEFAULT NULL,
  `servicio_id` int(11) DEFAULT NULL,
  `tipo_carrito` tinyint(4) NOT NULL DEFAULT 0,
  `cantidad_carrito` int(11) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_carrito_compra`),
  KEY `cliente_cedula` (`cliente_cedula`),
  KEY `fk_carrito_producto` (`producto_codigo`),
  KEY `fk_carrito_servicio` (`servicio_id`),
  CONSTRAINT `carrito_ibfk_1` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON UPDATE CASCADE,
  CONSTRAINT `fk_carrito_producto` FOREIGN KEY (`producto_codigo`) REFERENCES `productos` (`codigo`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_carrito_servicio` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id_servicio`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `carrito_compra` WRITE;
/*!40000 ALTER TABLE `carrito_compra` DISABLE KEYS */;
/*!40000 ALTER TABLE `carrito_compra` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `categorias`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `categorias` (
  `nombre_categoria` varchar(150) NOT NULL,
  `descripcion_categoria` varchar(500) DEFAULT NULL,
  `imagen_categoria` varchar(200) DEFAULT 'product-default-parts.png',
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`nombre_categoria`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `categorias` WRITE;
/*!40000 ALTER TABLE `categorias` DISABLE KEYS */;
/*!40000 ALTER TABLE `categorias` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_categorias_insert` AFTER INSERT ON categorias FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'CATEGORIAS', CONCAT('Categoria creada: ', NEW.nombre_categoria), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_categorias_update` AFTER UPDATE ON categorias FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'CATEGORIAS', CONCAT('Categoria desactivada: ', NEW.nombre_categoria), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'CATEGORIAS', CONCAT('Categoria modificada: ', OLD.nombre_categoria, ' -> ', NEW.nombre_categoria), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `cliente`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cliente` (
  `id_cliente` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_cliente` varchar(200) NOT NULL,
  `apellido_cliente` varchar(200) DEFAULT NULL,
  `correo_cliente` varchar(150) DEFAULT NULL,
  `identificador_cliente` varchar(20) NOT NULL,
  `telefono_cliente` varchar(20) DEFAULT NULL,
  `direccion_cliente` varchar(300) DEFAULT NULL,
  `tipo_cliente` varchar(20) NOT NULL DEFAULT 'natural',
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_cliente`),
  UNIQUE KEY `uq_cliente_identificador` (`identificador_cliente`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cliente` WRITE;
/*!40000 ALTER TABLE `cliente` DISABLE KEYS */;
/*!40000 ALTER TABLE `cliente` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_cliente_insert AFTER INSERT ON cliente FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'CLIENTES', CONCAT('Cliente registrado: ', NEW.identificador_cliente), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_cliente_update AFTER UPDATE ON cliente FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'CLIENTES', CONCAT('Cliente modificado: ', NEW.identificador_cliente), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `cliente_juridico`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cliente_juridico` (
  `id_juridica` int(11) NOT NULL AUTO_INCREMENT,
  `id_cliente` int(11) NOT NULL,
  `sector` varchar(150) DEFAULT NULL,
  `limite_credito` decimal(10,2) DEFAULT 0.00,
  `dias_credito` int(11) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_juridica`),
  UNIQUE KEY `uq_juridica_cliente` (`id_cliente`),
  CONSTRAINT `fk_juridica_cliente` FOREIGN KEY (`id_cliente`) REFERENCES `cliente` (`id_cliente`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cliente_juridico` WRITE;
/*!40000 ALTER TABLE `cliente_juridico` DISABLE KEYS */;
/*!40000 ALTER TABLE `cliente_juridico` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_juridica_insert AFTER INSERT ON cliente_juridico FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'EMPRESAS', CONCAT('Empresa registrada id cliente: ', NEW.id_cliente), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_juridica_update AFTER UPDATE ON cliente_juridico FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'EMPRESAS', CONCAT('Empresa modificada id cliente: ', NEW.id_cliente), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `cliente_natural`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cliente_natural` (
  `id_natural` int(11) NOT NULL AUTO_INCREMENT,
  `id_cliente` int(11) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `origen_registro` varchar(20) DEFAULT 'cliente',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_natural`),
  UNIQUE KEY `uq_natural_cliente` (`id_cliente`),
  KEY `fk_natural_usuario` (`usuario_id`),
  CONSTRAINT `fk_natural_cliente` FOREIGN KEY (`id_cliente`) REFERENCES `cliente` (`id_cliente`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_natural_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `db_mantenimiento`.`usuarios` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cliente_natural` WRITE;
/*!40000 ALTER TABLE `cliente_natural` DISABLE KEYS */;
/*!40000 ALTER TABLE `cliente_natural` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cliente_vehiculo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `cliente_vehiculo` (
  `id_cliente_vehiculo` int(11) NOT NULL AUTO_INCREMENT,
  `cliente_cedula` varchar(20) NOT NULL,
  `vehiculo_placa` varchar(20) NOT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_cliente_vehiculo`),
  UNIQUE KEY `uk_cliente_vehiculo` (`cliente_cedula`,`vehiculo_placa`),
  KEY `fk_cv_vehiculo` (`vehiculo_placa`),
  CONSTRAINT `fk_cv_cliente` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_cv_vehiculo` FOREIGN KEY (`vehiculo_placa`) REFERENCES `vehiculos` (`placa_vehiculo`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cliente_vehiculo` WRITE;
/*!40000 ALTER TABLE `cliente_vehiculo` DISABLE KEYS */;
/*!40000 ALTER TABLE `cliente_vehiculo` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `comisiones_mecanico`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `comisiones_mecanico` (
  `servicio_mecanico_id` int(11) NOT NULL,
  `precio_servicio_comision` decimal(10,2) NOT NULL,
  `porcentaje_comision` decimal(5,2) DEFAULT 30.00,
  PRIMARY KEY (`servicio_mecanico_id`),
  CONSTRAINT `comisiones_mecanico_ibfk_2` FOREIGN KEY (`servicio_mecanico_id`) REFERENCES `servicio_mecanico` (`id_servicio_mecanico`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `comisiones_mecanico` WRITE;
/*!40000 ALTER TABLE `comisiones_mecanico` DISABLE KEYS */;
/*!40000 ALTER TABLE `comisiones_mecanico` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_comisiones_mecanico_insert AFTER INSERT ON comisiones_mecanico FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'COMISIONES', CONCAT('Comision registrada servicio-mecanico: ', NEW.servicio_mecanico_id), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_comisiones_mecanico_update AFTER UPDATE ON comisiones_mecanico FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'COMISIONES', CONCAT('Comision actualizada servicio-mecanico: ', NEW.servicio_mecanico_id), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `comprobantes_pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `comprobantes_pago` (
  `id_comprobante_pago` int(11) NOT NULL AUTO_INCREMENT,
  `orden_venta_id` int(11) NOT NULL,
  `imagen_url` varchar(255) NOT NULL,
  `estado` varchar(30) NOT NULL DEFAULT 'pendiente',
  `fecha_comprobante` timestamp NOT NULL DEFAULT current_timestamp(),
  `observaciones` varchar(1000) DEFAULT NULL,
  PRIMARY KEY (`id_comprobante_pago`),
  KEY `orden_venta_id` (`orden_venta_id`),
  KEY `estado` (`estado`),
  KEY `idx_comprobante_estado_fecha` (`estado`,`fecha_comprobante`),
  CONSTRAINT `comprobantes_pago_ibfk_1` FOREIGN KEY (`orden_venta_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `comprobantes_pago` WRITE;
/*!40000 ALTER TABLE `comprobantes_pago` DISABLE KEYS */;
/*!40000 ALTER TABLE `comprobantes_pago` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_comprobantes_pago_insert AFTER INSERT ON comprobantes_pago FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'PAGOS', CONCAT('Comprobante de pago registrado orden ID: ', NEW.orden_venta_id), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_comprobantes_pago_update AFTER UPDATE ON comprobantes_pago FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), CASE WHEN NEW.estado='verificado' THEN 'aceptado' WHEN NEW.estado='rechazado' THEN 'rechazado' ELSE 'MODIFICAR' END, 'PAGOS', CONCAT('Comprobante de pago orden ID: ', NEW.orden_venta_id, ' Estado: ', NEW.estado), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `configuracion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `configuracion` (
  `clave` varchar(100) NOT NULL,
  `valor` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`clave`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `configuracion` WRITE;
/*!40000 ALTER TABLE `configuracion` DISABLE KEYS */;
INSERT INTO `configuracion` VALUES ('horario_atencion','de lunes a viernes de 8:00 a.m. a 5:30 p.m. y los sabados de 8:00 a.m. a 1:00 p.m.'),('politica_garantia','Los cauchos y baterias tienen garantia contra defectos de fabrica segun la marca; las baterias cuentan con garantia de 6 a 12 meses.'),('politica_envios','Las compras se retiran en la sucursal elegida. Para pedidos de flota coordinamos la entrega con la empresa.'),('direccion_empresa','Direccion Principal'),('email_empresa','soporte@transalcagroup.com'),('moneda','USD'),('nombre_empresa','Transalca C.A.'),('rif_empresa','J-00000000-0'),('telefono_empresa','0424-0000000'),('umbral_stock_bajo','5'),('vida_util_aceite_km','5000'),('vida_util_aceite_meses','6'),('vida_util_bateria_meses','24'),('vida_util_cauchos_meses','24'),('vida_util_filtros_meses','6'),('vida_util_frenos_meses','18'),('vida_util_refrigerante_meses','24'),('vida_util_servicio_general_meses','6');
/*!40000 ALTER TABLE `configuracion` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `creditos_orden_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `creditos_orden_venta` (
  `id_credito` int(11) NOT NULL AUTO_INCREMENT,
  `orden_venta_id` int(11) NOT NULL,
  `fecha_inicio_credito` date DEFAULT NULL,
  `fecha_vencimiento_credito` date DEFAULT NULL,
  `fecha_pago_credito` datetime DEFAULT NULL,
  `estado_credito` varchar(30) NOT NULL DEFAULT 'activo',
  `notificacion_7d` tinyint(1) DEFAULT 0,
  `notificacion_2d` tinyint(1) DEFAULT 0,
  `notificacion_vencido` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_credito`),
  UNIQUE KEY `uq_credito_orden` (`orden_venta_id`),
  CONSTRAINT `fk_credito_orden_venta` FOREIGN KEY (`orden_venta_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `creditos_orden_venta` WRITE;
/*!40000 ALTER TABLE `creditos_orden_venta` DISABLE KEYS */;
/*!40000 ALTER TABLE `creditos_orden_venta` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_creditos_insert AFTER INSERT ON creditos_orden_venta FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'CREDITO', CONCAT('Credito registrado orden: ', NEW.orden_venta_id), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_creditos_update AFTER UPDATE ON creditos_orden_venta FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'CREDITO', CASE WHEN NEW.estado_credito='pagado' THEN CONCAT('Credito pagado orden: ', NEW.orden_venta_id) ELSE CONCAT('Credito actualizado orden: ', NEW.orden_venta_id) END, COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `detalle_orden_compra`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `detalle_orden_compra` (
  `id_detalle_orden_compra` int(11) NOT NULL AUTO_INCREMENT,
  `orden_compra_id` int(11) NOT NULL,
  `producto_codigo` varchar(50) NOT NULL,
  `cantidad` int(11) NOT NULL DEFAULT 1,
  `precio_unitario_compra` decimal(10,2) NOT NULL,
  `subtotal` decimal(12,2) NOT NULL,
  PRIMARY KEY (`id_detalle_orden_compra`),
  KEY `orden_compra_id` (`orden_compra_id`),
  KEY `producto_codigo` (`producto_codigo`),
  CONSTRAINT `detalle_orden_compra_ibfk_1` FOREIGN KEY (`orden_compra_id`) REFERENCES `ordenes_compra` (`id_orden_compra`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `detalle_orden_compra_ibfk_2` FOREIGN KEY (`producto_codigo`) REFERENCES `productos` (`codigo`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `detalle_orden_compra` WRITE;
/*!40000 ALTER TABLE `detalle_orden_compra` DISABLE KEYS */;
/*!40000 ALTER TABLE `detalle_orden_compra` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `detalle_orden_venta_productos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `detalle_orden_venta_productos` (
  `id_detalle_orden_venta_producto` int(11) NOT NULL AUTO_INCREMENT,
  `orden_id` int(11) NOT NULL,
  `producto_codigo` varchar(50) NOT NULL,
  `cantidad_detalle_orden_venta_producto` int(11) NOT NULL DEFAULT 1,
  `precio_unitario_producto` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id_detalle_orden_venta_producto`),
  KEY `orden_id` (`orden_id`),
  KEY `producto_codigo` (`producto_codigo`),
  CONSTRAINT `detalle_orden_venta_productos_ibfk_1` FOREIGN KEY (`orden_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `detalle_orden_venta_productos_ibfk_2` FOREIGN KEY (`producto_codigo`) REFERENCES `productos` (`codigo`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `detalle_orden_venta_productos` WRITE;
/*!40000 ALTER TABLE `detalle_orden_venta_productos` DISABLE KEYS */;
/*!40000 ALTER TABLE `detalle_orden_venta_productos` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `detalle_orden_venta_servicios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `detalle_orden_venta_servicios` (
  `id_detalle_orden_venta_servicio` int(11) NOT NULL AUTO_INCREMENT,
  `orden_id` int(11) NOT NULL,
  `servicio_id` int(11) NOT NULL,
  `cantidad_detalle_orden_venta_servicio` int(11) NOT NULL DEFAULT 1,
  `precio_unitario_servicio` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id_detalle_orden_venta_servicio`),
  KEY `orden_id` (`orden_id`),
  KEY `servicio_id` (`servicio_id`),
  CONSTRAINT `detalle_orden_venta_servicios_ibfk_1` FOREIGN KEY (`orden_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `detalle_orden_venta_servicios_ibfk_2` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id_servicio`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `detalle_orden_venta_servicios` WRITE;
/*!40000 ALTER TABLE `detalle_orden_venta_servicios` DISABLE KEYS */;
/*!40000 ALTER TABLE `detalle_orden_venta_servicios` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `empresa_vehiculo_representante`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `empresa_vehiculo_representante` (
  `id_empresa_vehiculo_representante` int(11) NOT NULL AUTO_INCREMENT,
  `empresa_representante_id` int(11) NOT NULL,
  `vehiculo_placa` varchar(20) NOT NULL,
  `tipo_operacion` varchar(50) NOT NULL DEFAULT 'registro',
  `fecha_operacion` timestamp NOT NULL DEFAULT current_timestamp(),
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_empresa_vehiculo_representante`),
  KEY `fk_evr_vehiculo` (`vehiculo_placa`),
  KEY `fk_evr_empresa_representante` (`empresa_representante_id`),
  CONSTRAINT `fk_evr_empresa_representante` FOREIGN KEY (`empresa_representante_id`) REFERENCES `representante` (`id_empresa_representante`) ON UPDATE CASCADE,
  CONSTRAINT `fk_evr_vehiculo` FOREIGN KEY (`vehiculo_placa`) REFERENCES `vehiculos` (`placa_vehiculo`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `empresa_vehiculo_representante` WRITE;
/*!40000 ALTER TABLE `empresa_vehiculo_representante` DISABLE KEYS */;
/*!40000 ALTER TABLE `empresa_vehiculo_representante` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `historial_puntos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `historial_puntos` (
  `id_historial_punto` int(11) NOT NULL AUTO_INCREMENT,
  `tarjeta_id` int(11) NOT NULL,
  `puntos` int(11) NOT NULL,
  `tipo_historial_punto` varchar(30) NOT NULL DEFAULT 'suma',
  `descripcion_historial_punto` varchar(150) DEFAULT NULL,
  `fecha_historial_punto` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_historial_punto`),
  KEY `tarjeta_id` (`tarjeta_id`),
  KEY `tipo` (`tipo_historial_punto`),
  CONSTRAINT `historial_puntos_ibfk_1` FOREIGN KEY (`tarjeta_id`) REFERENCES `tarjeta_fidelidad` (`id_tarjeta_fidelidad`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `historial_puntos` WRITE;
/*!40000 ALTER TABLE `historial_puntos` DISABLE KEYS */;
/*!40000 ALTER TABLE `historial_puntos` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `marcas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `marcas` (
  `nombre_marca` varchar(150) NOT NULL,
  `descripcion_marca` varchar(500) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`nombre_marca`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `marcas` WRITE;
/*!40000 ALTER TABLE `marcas` DISABLE KEYS */;
/*!40000 ALTER TABLE `marcas` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_marcas_insert` AFTER INSERT ON marcas FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'MARCAS', CONCAT('Marca creada: ', NEW.nombre_marca), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_marcas_update` AFTER UPDATE ON marcas FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'MARCAS', CONCAT('Marca desactivada: ', NEW.nombre_marca), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'MARCAS', CONCAT('Marca modificada: ', OLD.nombre_marca, ' -> ', NEW.nombre_marca), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `mecanicos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `mecanicos` (
  `cedula_mecanico` varchar(20) NOT NULL,
  `cedula_prefijo` varchar(2) DEFAULT NULL,
  `nombre_mecanico` varchar(100) NOT NULL,
  `apellido_mecanico` varchar(100) NOT NULL,
  `telefono_mecanico` varchar(20) DEFAULT NULL,
  `especialidad_mecanico` varchar(200) DEFAULT NULL,
  `foto_perfil_mecanico` varchar(200) DEFAULT 'default.png',
  `usuario_id` int(11) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`cedula_mecanico`),
  KEY `fk_mecanicos_usuario` (`usuario_id`),
  CONSTRAINT `fk_mecanicos_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `db_mantenimiento`.`usuarios` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `mecanicos` WRITE;
/*!40000 ALTER TABLE `mecanicos` DISABLE KEYS */;
/*!40000 ALTER TABLE `mecanicos` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_mecanicos_insert` AFTER INSERT ON mecanicos FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'MECANICOS', CONCAT('Mecanico creado: ', NEW.cedula_mecanico), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_mecanicos_update` AFTER UPDATE ON mecanicos FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'MECANICOS', CONCAT('Estado mecanico cambiado: ', NEW.cedula_mecanico), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'MECANICOS', CONCAT('Mecanico modificado: ', OLD.cedula_mecanico), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `metodos_pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `metodos_pago` (
  `id_metodo_pago` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_metodo_pago` varchar(100) NOT NULL,
  `permite_credito` tinyint(1) NOT NULL DEFAULT 0,
  `estado` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `moneda` varchar(10) NOT NULL DEFAULT 'usd',
  `datos_metodo_pago` varchar(80) NOT NULL DEFAULT '',
  PRIMARY KEY (`id_metodo_pago`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `metodos_pago` WRITE;
/*!40000 ALTER TABLE `metodos_pago` DISABLE KEYS */;
/*!40000 ALTER TABLE `metodos_pago` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_metodos_pago_insert` AFTER INSERT ON metodos_pago FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'METODOS_PAGO', CONCAT('Método de pago creado: ', NEW.nombre_metodo_pago), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_metodos_pago_update` AFTER UPDATE ON metodos_pago FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'METODOS_PAGO', CONCAT('Método de pago eliminado: ', NEW.nombre_metodo_pago), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'METODOS_PAGO', CONCAT('Método de pago modificado: ', NEW.nombre_metodo_pago), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `notificaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notificaciones` (
  `id_notificacion` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) DEFAULT NULL,
  `cliente_cedula` varchar(20) DEFAULT NULL,
  `tipo_notificacion` varchar(30) NOT NULL DEFAULT 'sistema',
  `titulo_notificacion` varchar(200) DEFAULT NULL,
  `mensaje_notificacion` text DEFAULT NULL,
  `prioridad_notificacion` varchar(20) DEFAULT 'media',
  `leida` tinyint(1) DEFAULT 0,
  `enlace` varchar(500) DEFAULT NULL,
  `referencia` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_notificacion`),
  KEY `idx_notif_usuario_leida` (`usuario_id`,`leida`,`created_at`),
  KEY `idx_notif_cliente_leida` (`cliente_cedula`,`leida`,`created_at`),
  CONSTRAINT `fk_notificaciones_cliente` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `notificaciones` WRITE;
/*!40000 ALTER TABLE `notificaciones` DISABLE KEYS */;
/*!40000 ALTER TABLE `notificaciones` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `ordenes_compra`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ordenes_compra` (
  `id_orden_compra` int(11) NOT NULL AUTO_INCREMENT,
  `proveedor_rif` varchar(20) NOT NULL,
  `sucursal_id` int(11) NOT NULL,
  `fecha_orden_compra` timestamp NOT NULL DEFAULT current_timestamp(),
  `total_orden_compra` decimal(12,2) DEFAULT 0.00,
  `estado` varchar(30) NOT NULL DEFAULT 'pendiente',
  `observaciones_orden_compra` varchar(1000) DEFAULT NULL,
  PRIMARY KEY (`id_orden_compra`),
  KEY `proveedor_rif` (`proveedor_rif`),
  KEY `sucursal_id` (`sucursal_id`),
  CONSTRAINT `ordenes_compra_ibfk_1` FOREIGN KEY (`proveedor_rif`) REFERENCES `proveedores` (`rif_proveedor`) ON UPDATE CASCADE,
  CONSTRAINT `ordenes_compra_ibfk_2` FOREIGN KEY (`sucursal_id`) REFERENCES `sucursales` (`id_sucursal`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ordenes_compra` WRITE;
/*!40000 ALTER TABLE `ordenes_compra` DISABLE KEYS */;
/*!40000 ALTER TABLE `ordenes_compra` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_ordenes_compra_insert` AFTER INSERT ON ordenes_compra FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'ORDEN_COMPRA', CONCAT('Orden de compra creada ID: ', NEW.id_orden_compra), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_ordenes_compra_update` AFTER UPDATE ON ordenes_compra FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'ORDEN_COMPRA', CONCAT('Orden de compra modificada ID: ', NEW.id_orden_compra), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `ordenes_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ordenes_venta` (
  `id_orden_venta` int(11) NOT NULL AUTO_INCREMENT,
  `cliente_cedula` varchar(20) NOT NULL,
  `sucursal_id` int(11) DEFAULT NULL,
  `fecha_orden_venta` timestamp NOT NULL DEFAULT current_timestamp(),
  `total_orden_venta` decimal(12,2) DEFAULT 0.00,
  `estado` varchar(30) NOT NULL DEFAULT 'pendiente',
  `metodo_pago_id` int(11) DEFAULT NULL,
  `tasa_cambio_id` int(11) DEFAULT NULL,
  `tipo_pago` varchar(20) NOT NULL DEFAULT 'contado',
  PRIMARY KEY (`id_orden_venta`),
  KEY `sucursal_id` (`sucursal_id`),
  KEY `estado` (`estado`),
  KEY `idx_ordenes_venta_cliente` (`cliente_cedula`),
  KEY `fk_ordenes_venta_metodo_pago` (`metodo_pago_id`),
  KEY `fk_ordenes_venta_tasa_cambio` (`tasa_cambio_id`),
  KEY `idx_orden_estado_fecha` (`estado`,`fecha_orden_venta`),
  CONSTRAINT `fk_ordenes_venta_metodo_pago` FOREIGN KEY (`metodo_pago_id`) REFERENCES `metodos_pago` (`id_metodo_pago`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_ordenes_venta_tasa_cambio` FOREIGN KEY (`tasa_cambio_id`) REFERENCES `tasas_cambio` (`id_tasa_cambio`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `ordenes_venta_ibfk_1` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON UPDATE CASCADE,
  CONSTRAINT `ordenes_venta_ibfk_2` FOREIGN KEY (`sucursal_id`) REFERENCES `sucursales` (`id_sucursal`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ordenes_venta` WRITE;
/*!40000 ALTER TABLE `ordenes_venta` DISABLE KEYS */;
/*!40000 ALTER TABLE `ordenes_venta` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_ordenes_venta_insert AFTER INSERT ON ordenes_venta FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'ORDENES', CONCAT('Orden registrada ID: ', NEW.id_orden_venta), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_stock_orden_aprobada AFTER UPDATE ON ordenes_venta FOR EACH ROW
        BEGIN
            IF NEW.estado = 'aprobada' AND OLD.estado IN ('pendiente', 'procesando') THEN
                UPDATE stock s
                INNER JOIN detalle_orden_venta_productos d ON d.producto_codigo = s.producto_codigo
                    AND d.orden_id = NEW.id_orden_venta
                SET s.stock = s.stock - d.cantidad_detalle_orden_venta_producto
                WHERE (NEW.sucursal_id IS NULL OR s.sucursal_id = NEW.sucursal_id);
            ELSEIF OLD.estado = 'aprobada' AND NEW.estado IN ('rechazada', 'cancelada', 'anulada') THEN
                UPDATE stock s
                INNER JOIN detalle_orden_venta_productos d ON d.producto_codigo = s.producto_codigo
                    AND d.orden_id = NEW.id_orden_venta
                SET s.stock = s.stock + d.cantidad_detalle_orden_venta_producto
                WHERE (NEW.sucursal_id IS NULL OR s.sucursal_id = NEW.sucursal_id);
            END IF;
        END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_ordenes_venta_update AFTER UPDATE ON ordenes_venta FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'ORDENES', CONCAT('Orden modificada ID: ', NEW.id_orden_venta), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `pagos_credito`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pagos_credito` (
  `id_pago_credito` int(11) NOT NULL AUTO_INCREMENT,
  `id_credito` int(11) NOT NULL,
  `monto_pago` decimal(12,2) NOT NULL,
  `fecha_pago` timestamp NOT NULL DEFAULT current_timestamp(),
  `observaciones_pago` varchar(500) DEFAULT NULL,
  `revertido` tinyint(1) NOT NULL DEFAULT 0,
  `fecha_reversion` datetime DEFAULT NULL,
  PRIMARY KEY (`id_pago_credito`),
  KEY `fk_pago_credito` (`id_credito`),
  CONSTRAINT `fk_pago_credito` FOREIGN KEY (`id_credito`) REFERENCES `creditos_orden_venta` (`id_credito`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pagos_credito` WRITE;
/*!40000 ALTER TABLE `pagos_credito` DISABLE KEYS */;
/*!40000 ALTER TABLE `pagos_credito` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_pagos_credito_insert AFTER INSERT ON pagos_credito FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'CREDITO', CONCAT('Abono registrado credito: ', NEW.id_credito, ' por $', NEW.monto_pago), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `productos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `productos` (
  `codigo` varchar(50) NOT NULL,
  `nombre_producto` varchar(200) NOT NULL,
  `descripcion_producto` text DEFAULT NULL,
  `precio_producto` decimal(10,2) NOT NULL DEFAULT 0.00,
  `categoria` varchar(150) DEFAULT NULL,
  `marca` varchar(150) DEFAULT NULL,
  `imagen_producto` varchar(200) DEFAULT 'default_product.png',
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`codigo`),
  KEY `marca` (`marca`),
  KEY `fk_productos_categoria` (`categoria`),
  CONSTRAINT `fk_productos_categoria` FOREIGN KEY (`categoria`) REFERENCES `categorias` (`nombre_categoria`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `productos_ibfk_2` FOREIGN KEY (`marca`) REFERENCES `marcas` (`nombre_marca`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `productos` WRITE;
/*!40000 ALTER TABLE `productos` DISABLE KEYS */;
/*!40000 ALTER TABLE `productos` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_productos_insert` AFTER INSERT ON productos FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'PRODUCTOS', CONCAT('Producto creado: ', NEW.nombre_producto), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_productos_update` AFTER UPDATE ON productos FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'PRODUCTOS', CONCAT('Estado producto cambiado: ', NEW.codigo), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'PRODUCTOS', CONCAT('Producto modificado: ', OLD.codigo), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `promociones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `promociones` (
  `id_promocion` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_promocion` varchar(200) NOT NULL,
  `descripcion_promocion` text DEFAULT NULL,
  `tipo_promocion` varchar(30) NOT NULL DEFAULT 'puntos',
  `puntos_requeridos` int(11) DEFAULT 3,
  `recompensa_promocion` varchar(200) DEFAULT NULL,
  `imagen_tarjeta` varchar(200) DEFAULT 'default_card.png',
  `estado` tinyint(1) DEFAULT 1,
  `fecha_inicio_promocion` date DEFAULT NULL,
  `fecha_fin_promocion` date DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_promocion`),
  KEY `tipo` (`tipo_promocion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `promociones` WRITE;
/*!40000 ALTER TABLE `promociones` DISABLE KEYS */;
/*!40000 ALTER TABLE `promociones` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_promociones_insert` AFTER INSERT ON promociones FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'PROMOCIONES', CONCAT('Promocion creada: ', NEW.nombre_promocion), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_promociones_update` AFTER UPDATE ON promociones FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'PROMOCIONES', CONCAT('Estado promocion cambiado ID: ', NEW.id_promocion), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'PROMOCIONES', CONCAT('Promocion modificada ID: ', NEW.id_promocion), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `proveedores`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `proveedores` (
  `rif_proveedor` varchar(20) NOT NULL,
  `rif_prefijo` varchar(2) DEFAULT NULL,
  `nombre_proveedor` varchar(200) NOT NULL,
  `telefono_proveedor` varchar(20) DEFAULT NULL,
  `email_proveedor` varchar(150) DEFAULT NULL,
  `direccion_proveedor` varchar(300) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`rif_proveedor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `proveedores` WRITE;
/*!40000 ALTER TABLE `proveedores` DISABLE KEYS */;
/*!40000 ALTER TABLE `proveedores` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_proveedores_insert` AFTER INSERT ON proveedores FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'PROVEEDORES', CONCAT('Proveedor creado: ', NEW.rif_proveedor), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_proveedores_update` AFTER UPDATE ON proveedores FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'PROVEEDORES', CONCAT('Proveedor desactivado: ', NEW.rif_proveedor), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'PROVEEDORES', CONCAT('Proveedor modificado: ', NEW.rif_proveedor), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `qr_codes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `qr_codes` (
  `id_qr_code` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_cedula` varchar(20) NOT NULL,
  `tipo_qr_code` tinyint(4) NOT NULL DEFAULT 0,
  `contenido` varchar(4300) DEFAULT NULL,
  `utilidad` varchar(150) DEFAULT NULL,
  `referencia_qr_code` int(11) DEFAULT NULL,
  `promocion_id` int(11) DEFAULT NULL,
  `servicio_id` int(11) DEFAULT NULL,
  `orden_venta_id` int(11) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_qr_code`),
  KEY `idx_qr_referencia` (`tipo_qr_code`,`referencia_qr_code`),
  KEY `fk_qr_promocion` (`promocion_id`),
  KEY `fk_qr_servicio` (`servicio_id`),
  KEY `fk_qr_orden` (`orden_venta_id`),
  KEY `fk_qr_usuario` (`usuario_cedula`),
  CONSTRAINT `fk_qr_orden` FOREIGN KEY (`orden_venta_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_qr_promocion` FOREIGN KEY (`promocion_id`) REFERENCES `promociones` (`id_promocion`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_qr_servicio` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id_servicio`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `qr_codes` WRITE;
/*!40000 ALTER TABLE `qr_codes` DISABLE KEYS */;
/*!40000 ALTER TABLE `qr_codes` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_qr_codes_insert` AFTER INSERT ON qr_codes FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'QR', CONCAT('Codigo QR creado: ', NEW.utilidad), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_qr_codes_update` AFTER UPDATE ON qr_codes FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'QR', CONCAT('Codigo QR eliminado: ', NEW.utilidad), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'QR', CONCAT('Codigo QR modificado: ', NEW.utilidad), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `representante`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `representante` (
  `id_empresa_representante` int(11) NOT NULL AUTO_INCREMENT,
  `empresa_rif` varchar(20) NOT NULL,
  `representante_cedula` varchar(20) NOT NULL,
  `nombre_representante` varchar(100) NOT NULL,
  `apellido_representante` varchar(100) NOT NULL DEFAULT '',
  `telefono_representante` varchar(20) DEFAULT NULL,
  `email_representante` varchar(150) DEFAULT NULL,
  `cargo` varchar(50) NOT NULL DEFAULT 'Otro',
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_empresa_representante`),
  UNIQUE KEY `uk_representante_cedula` (`representante_cedula`),
  KEY `fk_er_empresa` (`empresa_rif`),
  CONSTRAINT `fk_er_empresa` FOREIGN KEY (`empresa_rif`) REFERENCES `cliente` (`identificador_cliente`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `representante` WRITE;
/*!40000 ALTER TABLE `representante` DISABLE KEYS */;
/*!40000 ALTER TABLE `representante` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `servicio_mecanico`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `servicio_mecanico` (
  `id_servicio_mecanico` int(11) NOT NULL AUTO_INCREMENT,
  `servicio_id` int(11) NOT NULL,
  `mecanico_cedula` varchar(20) DEFAULT NULL,
  `orden_venta_id` int(11) DEFAULT NULL,
  `fecha_servicio` timestamp NOT NULL DEFAULT current_timestamp(),
  `estado_servicio` varchar(30) NOT NULL DEFAULT 'sin_asignar',
  `observaciones_servicio` varchar(1000) DEFAULT NULL,
  `cliente_cedula` varchar(20) DEFAULT NULL,
  `vehiculo_placa` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`id_servicio_mecanico`),
  KEY `servicio_id` (`servicio_id`),
  KEY `mecanico_cedula` (`mecanico_cedula`),
  KEY `orden_venta_id` (`orden_venta_id`),
  KEY `estado` (`estado_servicio`),
  KEY `cliente_cedula` (`cliente_cedula`),
  KEY `vehiculo_placa` (`vehiculo_placa`),
  CONSTRAINT `fk_servicio_mecanico_cliente` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_servicio_mecanico_vehiculo` FOREIGN KEY (`vehiculo_placa`) REFERENCES `vehiculos` (`placa_vehiculo`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `servicio_mecanico_ibfk_1` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id_servicio`) ON UPDATE CASCADE,
  CONSTRAINT `servicio_mecanico_ibfk_2` FOREIGN KEY (`mecanico_cedula`) REFERENCES `mecanicos` (`cedula_mecanico`) ON UPDATE CASCADE,
  CONSTRAINT `servicio_mecanico_ibfk_3` FOREIGN KEY (`orden_venta_id`) REFERENCES `ordenes_venta` (`id_orden_venta`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `servicio_mecanico` WRITE;
/*!40000 ALTER TABLE `servicio_mecanico` DISABLE KEYS */;
/*!40000 ALTER TABLE `servicio_mecanico` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `servicio_sucursal`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `servicio_sucursal` (
  `servicio_id` int(11) NOT NULL,
  `sucursal_id` int(11) NOT NULL,
  `estado` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`servicio_id`,`sucursal_id`),
  KEY `sucursal_id` (`sucursal_id`),
  CONSTRAINT `servicio_sucursal_ibfk_1` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id_servicio`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `servicio_sucursal_ibfk_2` FOREIGN KEY (`sucursal_id`) REFERENCES `sucursales` (`id_sucursal`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `servicio_sucursal` WRITE;
/*!40000 ALTER TABLE `servicio_sucursal` DISABLE KEYS */;
/*!40000 ALTER TABLE `servicio_sucursal` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `servicios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `servicios` (
  `id_servicio` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_servicio` varchar(200) NOT NULL,
  `descripcion_servicio` text DEFAULT NULL,
  `precio_servicio` decimal(10,2) NOT NULL DEFAULT 0.00,
  `duracion_estimada` varchar(50) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `permite_filtros` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `tipo_servicio` varchar(50) NOT NULL DEFAULT 'general',
  PRIMARY KEY (`id_servicio`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `servicios` WRITE;
/*!40000 ALTER TABLE `servicios` DISABLE KEYS */;
/*!40000 ALTER TABLE `servicios` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_servicios_insert` AFTER INSERT ON servicios FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'SERVICIOS', CONCAT('Servicio creado: ', NEW.nombre_servicio), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_servicios_update` AFTER UPDATE ON servicios FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'SERVICIOS', CONCAT('Servicio desactivado: ', NEW.id_servicio), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'SERVICIOS', CONCAT('Servicio modificado: ', OLD.id_servicio), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `solicitudes_validacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `solicitudes_validacion` (
  `id_validacion` int(11) NOT NULL AUTO_INCREMENT,
  `tipo` varchar(50) NOT NULL,
  `comprobante_pago_id` int(11) NOT NULL,
  `estado_validacion` varchar(20) NOT NULL DEFAULT 'pendiente',
  `alerta_vista` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_validacion`),
  KEY `fk_sv_comprobante` (`comprobante_pago_id`),
  CONSTRAINT `fk_sv_comprobante` FOREIGN KEY (`comprobante_pago_id`) REFERENCES `comprobantes_pago` (`id_comprobante_pago`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `solicitudes_validacion` WRITE;
/*!40000 ALTER TABLE `solicitudes_validacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `solicitudes_validacion` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER trg_bitacora_solicitudes_validacion_update AFTER UPDATE ON solicitudes_validacion FOR EACH ROW BEGIN INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip) VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'ESCANER', CONCAT('Solicitud validacion ID ', NEW.id_validacion, ' respondida como ', NEW.estado_validacion), COALESCE(@current_ip, '127.0.0.1')); END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `stock`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `stock` (
  `producto_codigo` varchar(50) NOT NULL,
  `sucursal_id` int(11) NOT NULL,
  `stock` int(11) DEFAULT 0,
  `stock_minimo` int(11) DEFAULT 5,
  `ubicacion_stock` varchar(100) DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`producto_codigo`,`sucursal_id`),
  KEY `sucursal_id` (`sucursal_id`),
  CONSTRAINT `stock_ibfk_1` FOREIGN KEY (`producto_codigo`) REFERENCES `productos` (`codigo`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `stock_ibfk_2` FOREIGN KEY (`sucursal_id`) REFERENCES `sucursales` (`id_sucursal`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `stock` WRITE;
/*!40000 ALTER TABLE `stock` DISABLE KEYS */;
/*!40000 ALTER TABLE `stock` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_stock_update` AFTER UPDATE ON stock FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'INVENTARIO', CONCAT('Inventario modificado: ', NEW.producto_codigo, ' (nueva cantidad: ', NEW.stock, ')'), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `sucursales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sucursales` (
  `id_sucursal` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_sucursal` varchar(200) NOT NULL,
  `direccion_sucursal` varchar(300) DEFAULT NULL,
  `telefono_sucursal` varchar(20) DEFAULT NULL,
  `email_sucursal` varchar(150) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_sucursal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `sucursales` WRITE;
/*!40000 ALTER TABLE `sucursales` DISABLE KEYS */;
/*!40000 ALTER TABLE `sucursales` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_sucursales_insert` AFTER INSERT ON sucursales FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'SUCURSALES', CONCAT('Sucursal creada: ', NEW.nombre_sucursal), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_sucursales_update` AFTER UPDATE ON sucursales FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'SUCURSALES', CONCAT('Sucursal desactivada: ', NEW.id_sucursal), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'SUCURSALES', CONCAT('Sucursal modificada: ', NEW.nombre_sucursal), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `tarjeta_fidelidad`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `tarjeta_fidelidad` (
  `id_tarjeta_fidelidad` int(11) NOT NULL AUTO_INCREMENT,
  `cliente_cedula` varchar(20) NOT NULL,
  `promocion_id` int(11) NOT NULL,
  `puntos_acumulados` int(11) DEFAULT 0,
  `canjeada` tinyint(1) DEFAULT 0,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_tarjeta_fidelidad`),
  KEY `cliente_cedula` (`cliente_cedula`),
  KEY `promocion_id` (`promocion_id`),
  CONSTRAINT `tarjeta_fidelidad_ibfk_1` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON UPDATE CASCADE,
  CONSTRAINT `tarjeta_fidelidad_ibfk_2` FOREIGN KEY (`promocion_id`) REFERENCES `promociones` (`id_promocion`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tarjeta_fidelidad` WRITE;
/*!40000 ALTER TABLE `tarjeta_fidelidad` DISABLE KEYS */;
/*!40000 ALTER TABLE `tarjeta_fidelidad` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_tarjeta_fidelidad_insert` AFTER INSERT ON tarjeta_fidelidad FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'PROMOCIONES', CONCAT('Tarjeta de fidelidad asignada a: ', NEW.cliente_cedula), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_auto_canje_tarjeta` BEFORE UPDATE ON tarjeta_fidelidad FOR EACH ROW BEGIN
    DECLARE v_puntos_req INT DEFAULT 0;
    IF NEW.canjeada = 0 THEN
        SELECT puntos_requeridos INTO v_puntos_req FROM promociones WHERE id_promocion = NEW.promocion_id LIMIT 1;
        IF NEW.puntos_acumulados >= v_puntos_req THEN
            SET NEW.canjeada = 1;
        END IF;
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `tasas_cambio`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `tasas_cambio` (
  `id_tasa_cambio` int(11) NOT NULL AUTO_INCREMENT,
  `fecha_tasa_cambio` date NOT NULL,
  `tipo_tasa_cambio` varchar(20) NOT NULL DEFAULT 'bcv',
  `monto` decimal(12,4) NOT NULL,
  `fuente` varchar(100) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_tasa_cambio`),
  KEY `idx_tasas_cambio_fecha_tipo` (`fecha_tasa_cambio`,`tipo_tasa_cambio`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tasas_cambio` WRITE;
/*!40000 ALTER TABLE `tasas_cambio` DISABLE KEYS */;
/*!40000 ALTER TABLE `tasas_cambio` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_tasas_cambio_insert` AFTER INSERT ON tasas_cambio FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'TASA_CAMBIO', CONCAT('Tasa de cambio creada ID: ', NEW.id_tasa_cambio), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_tasas_cambio_update` AFTER UPDATE ON tasas_cambio FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'TASA_CAMBIO', CONCAT('Tasa de cambio modificada ID: ', NEW.id_tasa_cambio), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `ticket_respuestas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ticket_respuestas` (
  `id_ticket_respuesta` int(11) NOT NULL AUTO_INCREMENT,
  `ticket_id` int(11) NOT NULL,
  `autor_id` int(11) NOT NULL,
  `autor_tipo` varchar(20) NOT NULL,
  `mensaje_ticket_respuesta` text NOT NULL,
  `adjunto_url` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_ticket_respuesta`),
  KEY `ticket_id` (`ticket_id`),
  CONSTRAINT `ticket_respuestas_ibfk_1` FOREIGN KEY (`ticket_id`) REFERENCES `tickets_soporte` (`id_ticket_soporte`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ticket_respuestas` WRITE;
/*!40000 ALTER TABLE `ticket_respuestas` DISABLE KEYS */;
/*!40000 ALTER TABLE `ticket_respuestas` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_ticket_respuestas_insert` AFTER INSERT ON ticket_respuestas FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'TICKETS', CONCAT('Respuesta a ticket registrada para ticket ID: ', NEW.ticket_id), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `tickets_soporte`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `tickets_soporte` (
  `id_ticket_soporte` int(11) NOT NULL AUTO_INCREMENT,
  `cliente_cedula` varchar(20) NOT NULL,
  `asunto` varchar(300) NOT NULL,
  `descripcion_ticket_soporte` text DEFAULT NULL,
  `estado` varchar(30) NOT NULL DEFAULT 'abierto',
  `prioridad_ticket` varchar(20) DEFAULT 'media',
  `referencia_tipo` varchar(20) NOT NULL DEFAULT 'general',
  `referencia_id` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_ticket_soporte`),
  KEY `idx_ticket_cliente` (`cliente_cedula`),
  CONSTRAINT `tickets_soporte_ibfk_1` FOREIGN KEY (`cliente_cedula`) REFERENCES `cliente` (`identificador_cliente`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tickets_soporte` WRITE;
/*!40000 ALTER TABLE `tickets_soporte` DISABLE KEYS */;
/*!40000 ALTER TABLE `tickets_soporte` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_tickets_soporte_insert` AFTER INSERT ON tickets_soporte FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'TICKETS', CONCAT('Ticket creado ID: ', NEW.id_ticket_soporte), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_tickets_soporte_update` AFTER UPDATE ON tickets_soporte FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'TICKETS', CONCAT('Ticket modificado ID: ', NEW.id_ticket_soporte), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `vehiculos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `vehiculos` (
  `marca_vehiculo` varchar(100) NOT NULL,
  `modelo_vehiculo` varchar(100) NOT NULL,
  `anio_vehiculo` smallint(6) DEFAULT NULL,
  `placa_vehiculo` varchar(20) NOT NULL,
  `color_vehiculo` varchar(50) DEFAULT NULL,
  `tipo_vehiculo` varchar(50) DEFAULT NULL,
  `tipo_combustible` varchar(20) DEFAULT 'gasolina',
  `kilometraje_actual` int(11) DEFAULT 0,
  `aceite_info` varchar(200) DEFAULT NULL,
  `filtros_info` text DEFAULT NULL,
  `refrigerante_info` varchar(200) DEFAULT NULL,
  `observaciones_vehiculo` text DEFAULT NULL,
  `cauchos_vehiculo` longtext DEFAULT NULL,
  `titulo_vehiculo` varchar(255) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`placa_vehiculo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `vehiculos` WRITE;
/*!40000 ALTER TABLE `vehiculos` DISABLE KEYS */;
/*!40000 ALTER TABLE `vehiculos` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_vehiculos_insert` AFTER INSERT ON vehiculos FOR EACH ROW BEGIN
        INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'VEHICULOS', CONCAT('Vehiculo registrado placa: ', NEW.placa_vehiculo), COALESCE(@current_ip, '127.0.0.1'));
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_vehiculos_update` AFTER UPDATE ON vehiculos FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'VEHICULOS', CONCAT('Vehiculo desactivado placa: ', NEW.placa_vehiculo), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO db_mantenimiento.bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'VEHICULOS', CONCAT('Vehiculo modificado placa: ', NEW.placa_vehiculo), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `vw_catalogo_productos`;
/*!50001 DROP VIEW IF EXISTS `vw_catalogo_productos`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_catalogo_productos` AS SELECT
 1 AS `codigo`,
  1 AS `nombre`,
  1 AS `descripcion`,
  1 AS `precio`,
  1 AS `categoria_nombre`,
  1 AS `marca_nombre`,
  1 AS `imagen`,
  1 AS `estado`,
  1 AS `categoria_imagen`,
  1 AS `stock_total`,
  1 AS `stock_minimo_referencia`,
  1 AS `estado_stock`,
  1 AS `sucursal_nombre`,
  1 AS `sucursal_ids` */;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `vw_empresas_detalle`;
/*!50001 DROP VIEW IF EXISTS `vw_empresas_detalle`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_empresas_detalle` AS SELECT
 1 AS `id_cliente`,
  1 AS `id_juridica`,
  1 AS `identificador_cliente`,
  1 AS `cedula`,
  1 AS `rif`,
  1 AS `rif_prefijo`,
  1 AS `nombre_cliente`,
  1 AS `razon_social`,
  1 AS `nombre`,
  1 AS `apellido`,
  1 AS `nombre_comercial`,
  1 AS `correo_cliente`,
  1 AS `email`,
  1 AS `telefono_cliente`,
  1 AS `telefono`,
  1 AS `direccion_cliente`,
  1 AS `direccion`,
  1 AS `sector`,
  1 AS `limite_credito`,
  1 AS `dias_credito`,
  1 AS `tipo_cliente`,
  1 AS `estado`,
  1 AS `created_at`,
  1 AS `updated_at`,
  1 AS `estado_credito`,
  1 AS `credito_vencimiento`,
  1 AS `flota_count`,
  1 AS `representantes_count` */;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `vw_reporte_pagos`;
/*!50001 DROP VIEW IF EXISTS `vw_reporte_pagos`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_reporte_pagos` AS SELECT
 1 AS `id`,
  1 AS `cliente_cedula`,
  1 AS `orden_id`,
  1 AS `referencia`,
  1 AS `monto`,
  1 AS `moneda`,
  1 AS `metodo`,
  1 AS `fecha_ts`,
  1 AS `fecha`,
  1 AS `estado`,
  1 AS `nombre`,
  1 AS `apellido`,
  1 AS `tipo_cliente`,
  1 AS `razon_social` */;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `vw_reporte_ventas`;
/*!50001 DROP VIEW IF EXISTS `vw_reporte_ventas`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_reporte_ventas` AS SELECT
 1 AS `id`,
  1 AS `cliente_cedula`,
  1 AS `fecha_ts`,
  1 AS `fecha`,
  1 AS `total`,
  1 AS `estado`,
  1 AS `nombre`,
  1 AS `apellido`,
  1 AS `tipo_cliente`,
  1 AS `razon_social` */;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `vw_servicios_mecanicos_detalle`;
/*!50001 DROP VIEW IF EXISTS `vw_servicios_mecanicos_detalle`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_servicios_mecanicos_detalle` AS SELECT
 1 AS `id`,
  1 AS `servicio_id`,
  1 AS `servicio_nombre`,
  1 AS `precio`,
  1 AS `mecanico_cedula`,
  1 AS `mecanico_nombre`,
  1 AS `cliente_cedula`,
  1 AS `cliente_nombre`,
  1 AS `vehiculo_placa`,
  1 AS `vehiculo_marca`,
  1 AS `vehiculo_modelo`,
  1 AS `orden_venta_id`,
  1 AS `estado`,
  1 AS `observaciones`,
  1 AS `fecha_ts`,
  1 AS `fecha`,
  1 AS `porcentaje_comision`,
  1 AS `monto_comision` */;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `vw_stock_detalle`;
/*!50001 DROP VIEW IF EXISTS `vw_stock_detalle`*/;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8;
/*!50001 CREATE VIEW `vw_stock_detalle` AS SELECT
 1 AS `producto_codigo`,
  1 AS `sucursal_id`,
  1 AS `stock`,
  1 AS `stock_minimo`,
  1 AS `ubicacion_stock`,
  1 AS `updated_at`,
  1 AS `producto_nombre`,
  1 AS `codigo`,
  1 AS `precio`,
  1 AS `categoria_nombre`,
  1 AS `sucursal_nombre`,
  1 AS `ubicacion` */;
SET character_set_client = @saved_cs_client;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_ZERO_IN_DATE,NO_ZERO_DATE,NO_ENGINE_SUBSTITUTION' */ ;
/*!50003 DROP FUNCTION IF EXISTS `fn_calcular_total_orden` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE FUNCTION `fn_calcular_total_orden`(p_orden_id INT, p_tipo VARCHAR(10)) RETURNS decimal(12,2)
    DETERMINISTIC
BEGIN
            DECLARE v_total DECIMAL(12,2) DEFAULT 0.00;
            SELECT COALESCE((SELECT SUM(cantidad_detalle_orden_venta_producto * precio_unitario_producto) FROM detalle_orden_venta_productos WHERE orden_id = p_orden_id),0)
                 + COALESCE((SELECT SUM(cantidad_detalle_orden_venta_servicio * precio_unitario_servicio) FROM detalle_orden_venta_servicios WHERE orden_id = p_orden_id),0)
            INTO v_total;
            RETURN v_total;
        END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP FUNCTION IF EXISTS `fn_stock_disponible` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE FUNCTION `fn_stock_disponible`(`p_producto_codigo` VARCHAR(50), `p_sucursal_id` INT) RETURNS int(11)
    DETERMINISTIC
BEGIN
            DECLARE v_stock INT DEFAULT 0;
            IF p_sucursal_id IS NULL THEN
                SELECT COALESCE(SUM(stock), 0) INTO v_stock FROM stock WHERE producto_codigo = p_producto_codigo;
            ELSE
                SELECT COALESCE(stock, 0) INTO v_stock FROM stock WHERE producto_codigo = p_producto_codigo AND sucursal_id = p_sucursal_id;
            END IF;
            RETURN v_stock;
        END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_ajustar_stock_producto` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE PROCEDURE `sp_ajustar_stock_producto`(
    IN p_producto_codigo VARCHAR(50),
    IN p_sucursal_id INT,
    IN p_cantidad INT,
    IN p_tipo_ajuste VARCHAR(20),
    IN p_motivo VARCHAR(255)
)
BEGIN
    DECLARE v_stock_actual INT DEFAULT 0;
    DECLARE v_nuevo_stock INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM productos WHERE codigo = p_producto_codigo) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El producto no existe.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM sucursales WHERE id_sucursal = p_sucursal_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La sucursal no existe.';
    END IF;

    SELECT COALESCE(stock, 0) INTO v_stock_actual 
    FROM stock 
    WHERE producto_codigo = p_producto_codigo AND sucursal_id = p_sucursal_id 
    FOR UPDATE;

    IF UPPER(p_tipo_ajuste) = 'INGRESO' THEN
        SET v_nuevo_stock = v_stock_actual + p_cantidad;
    ELSEIF UPPER(p_tipo_ajuste) = 'EGRESO' THEN
        IF v_stock_actual < p_cantidad THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stock insuficiente para realizar el egreso.';
        END IF;
        SET v_nuevo_stock = v_stock_actual - p_cantidad;
    ELSEIF UPPER(p_tipo_ajuste) = 'REEMPLAZO' THEN
        SET v_nuevo_stock = p_cantidad;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tipo de ajuste no valido. Use INGRESO, EGRESO o REEMPLAZO.';
    END IF;

    IF v_nuevo_stock < 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'El stock resultante no puede ser negativo.';
    END IF;

    INSERT INTO stock (producto_codigo, sucursal_id, stock, updated_at)
    VALUES (p_producto_codigo, p_sucursal_id, v_nuevo_stock, NOW())
    ON DUPLICATE KEY UPDATE 
        stock = v_nuevo_stock, 
        updated_at = NOW();

    COMMIT;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_aprobar_pago` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE PROCEDURE `sp_aprobar_pago`(IN p_comprobante_id INT)
BEGIN
    DECLARE v_orden INT DEFAULT NULL;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    START TRANSACTION;
    SELECT orden_venta_id INTO v_orden FROM comprobantes_pago WHERE id_comprobante_pago = p_comprobante_id;
    UPDATE comprobantes_pago SET estado = 'verificado' WHERE id_comprobante_pago = p_comprobante_id;
    UPDATE ordenes_venta SET estado = 'aprobada' WHERE id_orden_venta = v_orden;
    UPDATE solicitudes_validacion sv INNER JOIN comprobantes_pago cp ON cp.id_comprobante_pago = sv.comprobante_pago_id
      SET sv.estado_validacion = 'aprobada' WHERE sv.estado_validacion = 'pendiente' AND cp.orden_venta_id = v_orden;
    COMMIT;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_completar_servicio_mecanico` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE PROCEDURE `sp_completar_servicio_mecanico`(
    IN p_servicio_mecanico_id INT,
    IN p_porcentaje_comision DECIMAL(5,2),
    IN p_observaciones VARCHAR(255)
)
BEGIN
    DECLARE v_mecanico_cedula VARCHAR(20) DEFAULT NULL;
    DECLARE v_precio DECIMAL(10,2) DEFAULT 0.00;
    DECLARE v_porcentaje DECIMAL(5,2) DEFAULT 10.00;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    
    START TRANSACTION;
    
    SELECT sm.mecanico_cedula, s.precio_servicio 
    INTO v_mecanico_cedula, v_precio
    FROM servicio_mecanico sm
    INNER JOIN servicios s ON sm.servicio_id = s.id_servicio
    WHERE sm.id_servicio_mecanico = p_servicio_mecanico_id;
    
    IF v_mecanico_cedula IS NOT NULL AND v_mecanico_cedula != '' THEN
        IF p_porcentaje_comision IS NOT NULL AND p_porcentaje_comision > 0 THEN
            SET v_porcentaje = p_porcentaje_comision;
        END IF;
        
        INSERT INTO comisiones_mecanico (servicio_mecanico_id, precio_servicio_comision, porcentaje_comision)
        VALUES (p_servicio_mecanico_id, v_precio, v_porcentaje)
        ON DUPLICATE KEY UPDATE 
            precio_servicio_comision = v_precio, 
            porcentaje_comision = v_porcentaje;
    END IF;
    
    UPDATE servicio_mecanico 
    SET estado_servicio = 'completado',
        observaciones_servicio = COALESCE(p_observaciones, observaciones_servicio)
    WHERE id_servicio_mecanico = p_servicio_mecanico_id;
    
    COMMIT;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_rechazar_pago` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE PROCEDURE `sp_rechazar_pago`(IN p_comprobante_id INT, IN p_observaciones VARCHAR(500))
BEGIN
    DECLARE v_orden INT DEFAULT NULL;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    START TRANSACTION;
    SELECT orden_venta_id INTO v_orden FROM comprobantes_pago WHERE id_comprobante_pago = p_comprobante_id;
    UPDATE comprobantes_pago SET estado = 'rechazado', observaciones = p_observaciones WHERE id_comprobante_pago = p_comprobante_id;
    UPDATE ordenes_venta SET estado = 'rechazada' WHERE id_orden_venta = v_orden;
    UPDATE solicitudes_validacion sv INNER JOIN comprobantes_pago cp ON cp.id_comprobante_pago = sv.comprobante_pago_id
      SET sv.estado_validacion = 'rechazada' WHERE sv.estado_validacion = 'pendiente' AND cp.orden_venta_id = v_orden;
    COMMIT;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_registrar_o_actualizar_empresa` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
DELIMITER ;;
CREATE PROCEDURE `sp_registrar_o_actualizar_empresa`(
    IN p_rif VARCHAR(50),
    IN p_razon_social VARCHAR(150),
    IN p_correo VARCHAR(100),
    IN p_telefono VARCHAR(50),
    IN p_direccion VARCHAR(255),
    IN p_sector VARCHAR(150),
    IN p_limite_credito DECIMAL(10,2),
    IN p_dias_credito INT
)
BEGIN
    DECLARE v_cliente_id INT DEFAULT NULL;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
    
    START TRANSACTION;
    
    SELECT id_cliente INTO v_cliente_id 
    FROM cliente 
    WHERE identificador_cliente = p_rif 
    LIMIT 1;
    
    IF v_cliente_id IS NOT NULL THEN
        UPDATE cliente 
        SET nombre_cliente = p_razon_social,
            telefono_cliente = p_telefono,
            correo_cliente = p_correo,
            direccion_cliente = p_direccion,
            tipo_cliente = 'juridica',
            estado = 1
        WHERE id_cliente = v_cliente_id;
        
        IF EXISTS (SELECT 1 FROM cliente_juridico WHERE id_cliente = v_cliente_id) THEN
            UPDATE cliente_juridico 
            SET sector = p_sector,
                limite_credito = COALESCE(p_limite_credito, 0.00),
                dias_credito = COALESCE(p_dias_credito, 0)
            WHERE id_cliente = v_cliente_id;
        ELSE
            INSERT INTO cliente_juridico (id_cliente, sector, limite_credito, dias_credito)
            VALUES (v_cliente_id, p_sector, COALESCE(p_limite_credito, 0.00), COALESCE(p_dias_credito, 0));
        END IF;
    ELSE
        INSERT INTO cliente (nombre_cliente, correo_cliente, identificador_cliente, telefono_cliente, direccion_cliente, tipo_cliente, estado)
        VALUES (p_razon_social, p_correo, p_rif, p_telefono, p_direccion, 'juridica', 1);
        
        SET v_cliente_id = LAST_INSERT_ID();
        
        INSERT INTO cliente_juridico (id_cliente, sector, limite_credito, dias_credito)
        VALUES (v_cliente_id, p_sector, COALESCE(p_limite_credito, 0.00), COALESCE(p_dias_credito, 0));
    END IF;
    
    COMMIT;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50001 DROP VIEW IF EXISTS `vw_catalogo_productos`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_catalogo_productos` AS select `p`.`codigo` AS `codigo`,`p`.`nombre_producto` AS `nombre`,`p`.`descripcion_producto` AS `descripcion`,`p`.`precio_producto` AS `precio`,`p`.`categoria` AS `categoria_nombre`,`p`.`marca` AS `marca_nombre`,`p`.`imagen_producto` AS `imagen`,`p`.`estado` AS `estado`,`c`.`imagen_categoria` AS `categoria_imagen`,coalesce(sum(`st`.`stock`),0) AS `stock_total`,coalesce(min(`st`.`stock_minimo`),5) AS `stock_minimo_referencia`,case when `p`.`estado` = 0 then 'INACTIVO' when coalesce(sum(`st`.`stock`),0) <= 0 then 'AGOTADO' when coalesce(sum(`st`.`stock`),0) <= coalesce(min(`st`.`stock_minimo`),5) then 'BAJO' else 'DISPONIBLE' end AS `estado_stock`,coalesce(group_concat(distinct `su`.`nombre_sucursal` order by `su`.`nombre_sucursal` ASC separator ', '),'Sin stock') AS `sucursal_nombre`,group_concat(distinct `st`.`sucursal_id` order by `st`.`sucursal_id` ASC separator ',') AS `sucursal_ids` from (((`productos` `p` left join `categorias` `c` on(`p`.`categoria` = `c`.`nombre_categoria`)) left join `stock` `st` on(`p`.`codigo` = `st`.`producto_codigo`)) left join `sucursales` `su` on(`st`.`sucursal_id` = `su`.`id_sucursal`)) group by `p`.`codigo`,`p`.`nombre_producto`,`p`.`descripcion_producto`,`p`.`precio_producto`,`p`.`categoria`,`p`.`marca`,`p`.`imagen_producto`,`p`.`estado`,`c`.`imagen_categoria` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!50001 DROP VIEW IF EXISTS `vw_empresas_detalle`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_empresas_detalle` AS select `c`.`id_cliente` AS `id_cliente`,`j`.`id_juridica` AS `id_juridica`,`c`.`identificador_cliente` AS `identificador_cliente`,`c`.`identificador_cliente` AS `cedula`,`c`.`identificador_cliente` AS `rif`,NULL AS `rif_prefijo`,`c`.`nombre_cliente` AS `nombre_cliente`,`c`.`nombre_cliente` AS `razon_social`,`c`.`nombre_cliente` AS `nombre`,'' AS `apellido`,NULL AS `nombre_comercial`,`c`.`correo_cliente` AS `correo_cliente`,`c`.`correo_cliente` AS `email`,`c`.`telefono_cliente` AS `telefono_cliente`,`c`.`telefono_cliente` AS `telefono`,`c`.`direccion_cliente` AS `direccion_cliente`,`c`.`direccion_cliente` AS `direccion`,`j`.`sector` AS `sector`,coalesce(`j`.`limite_credito`,0.00) AS `limite_credito`,coalesce(`j`.`dias_credito`,0) AS `dias_credito`,`c`.`tipo_cliente` AS `tipo_cliente`,`c`.`estado` AS `estado`,`c`.`created_at` AS `created_at`,`c`.`updated_at` AS `updated_at`,case when exists(select 1 from (`creditos_orden_venta` `cr` join `ordenes_venta` `ov` on(`ov`.`id_orden_venta` = `cr`.`orden_venta_id`)) where `ov`.`cliente_cedula` = `c`.`identificador_cliente` and `cr`.`estado_credito` not in ('pagado','anulado') and `ov`.`total_orden_venta` - coalesce((select sum(`pc`.`monto_pago`) from `pagos_credito` `pc` where `pc`.`id_credito` = `cr`.`id_credito`),0) > 0 and (`cr`.`estado_credito` = 'vencido' or `cr`.`fecha_vencimiento_credito` is not null and `cr`.`fecha_vencimiento_credito` <= curdate()) limit 1) then 'deudora' when exists(select 1 from (`creditos_orden_venta` `cr` join `ordenes_venta` `ov` on(`ov`.`id_orden_venta` = `cr`.`orden_venta_id`)) where `ov`.`cliente_cedula` = `c`.`identificador_cliente` and `cr`.`estado_credito` in ('pendiente','aprobado','activo') and `ov`.`total_orden_venta` - coalesce((select sum(`pc`.`monto_pago`) from `pagos_credito` `pc` where `pc`.`id_credito` = `cr`.`id_credito`),0) > 0 and (`cr`.`fecha_vencimiento_credito` is null or `cr`.`fecha_vencimiento_credito` > curdate()) limit 1) then 'credito_activo' else 'al_dia' end AS `estado_credito`,(select min(`cr`.`fecha_vencimiento_credito`) from (`creditos_orden_venta` `cr` join `ordenes_venta` `ov` on(`ov`.`id_orden_venta` = `cr`.`orden_venta_id`)) where `ov`.`cliente_cedula` = `c`.`identificador_cliente` and `cr`.`estado_credito` not in ('pagado','anulado') and `ov`.`total_orden_venta` - coalesce((select sum(`pc`.`monto_pago`) from `pagos_credito` `pc` where `pc`.`id_credito` = `cr`.`id_credito`),0) > 0) AS `credito_vencimiento`,(select count(0) from (`cliente_vehiculo` `cv` join `vehiculos` `v` on(`cv`.`vehiculo_placa` = `v`.`placa_vehiculo`)) where `cv`.`cliente_cedula` = `c`.`identificador_cliente` and `cv`.`estado` = 1 and `v`.`estado` = 1) AS `flota_count`,(select count(0) from `representante` `r` where `r`.`empresa_rif` = `c`.`identificador_cliente` and `r`.`estado` = 1) AS `representantes_count` from (`cliente` `c` join `cliente_juridico` `j` on(`j`.`id_cliente` = `c`.`id_cliente`)) where `c`.`tipo_cliente` = 'juridica' */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!50001 DROP VIEW IF EXISTS `vw_reporte_pagos`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_reporte_pagos` AS select `cp`.`id_comprobante_pago` AS `id`,`ov`.`cliente_cedula` AS `cliente_cedula`,`cp`.`orden_venta_id` AS `orden_id`,concat('IMG-',`cp`.`id_comprobante_pago`) AS `referencia`,`ov`.`total_orden_venta` AS `monto`,coalesce(`mp`.`moneda`,'USD') AS `moneda`,`mp`.`nombre_metodo_pago` AS `metodo`,`cp`.`fecha_comprobante` AS `fecha_ts`,date_format(`cp`.`fecha_comprobante`,'%Y-%m-%dT%H:%i:%s') AS `fecha`,`cp`.`estado` AS `estado`,`c`.`nombre_cliente` AS `nombre`,'' AS `apellido`,`c`.`tipo_cliente` AS `tipo_cliente`,`c`.`nombre_cliente` AS `razon_social` from (((`comprobantes_pago` `cp` join `ordenes_venta` `ov` on(`cp`.`orden_venta_id` = `ov`.`id_orden_venta`)) left join `metodos_pago` `mp` on(`mp`.`id_metodo_pago` = `ov`.`metodo_pago_id`)) left join `cliente` `c` on(`ov`.`cliente_cedula` = `c`.`identificador_cliente`)) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!50001 DROP VIEW IF EXISTS `vw_reporte_ventas`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_reporte_ventas` AS select `ov`.`id_orden_venta` AS `id`,`ov`.`cliente_cedula` AS `cliente_cedula`,`ov`.`fecha_orden_venta` AS `fecha_ts`,date_format(`ov`.`fecha_orden_venta`,'%Y-%m-%dT%H:%i:%s') AS `fecha`,`ov`.`total_orden_venta` AS `total`,`ov`.`estado` AS `estado`,`c`.`nombre_cliente` AS `nombre`,'' AS `apellido`,`c`.`tipo_cliente` AS `tipo_cliente`,`c`.`nombre_cliente` AS `razon_social` from (`ordenes_venta` `ov` left join `cliente` `c` on(`ov`.`cliente_cedula` = `c`.`identificador_cliente`)) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!50001 DROP VIEW IF EXISTS `vw_servicios_mecanicos_detalle`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_servicios_mecanicos_detalle` AS select `sm`.`id_servicio_mecanico` AS `id`,`sm`.`servicio_id` AS `servicio_id`,`s`.`nombre_servicio` AS `servicio_nombre`,`s`.`precio_servicio` AS `precio`,`sm`.`mecanico_cedula` AS `mecanico_cedula`,concat(coalesce(`m`.`nombre_mecanico`,''),' ',coalesce(`m`.`apellido_mecanico`,'')) AS `mecanico_nombre`,coalesce(`sm`.`cliente_cedula`,`ov`.`cliente_cedula`) AS `cliente_cedula`,concat(coalesce(`c`.`nombre_cliente`,''),' ',coalesce(`c`.`apellido_cliente`,'')) AS `cliente_nombre`,coalesce(`sm`.`vehiculo_placa`,`bv`.`vehiculo_placa`) AS `vehiculo_placa`,`v`.`marca_vehiculo` AS `vehiculo_marca`,`v`.`modelo_vehiculo` AS `vehiculo_modelo`,`sm`.`orden_venta_id` AS `orden_venta_id`,`sm`.`estado_servicio` AS `estado`,`sm`.`observaciones_servicio` AS `observaciones`,`sm`.`fecha_servicio` AS `fecha_ts`,date_format(`sm`.`fecha_servicio`,'%Y-%m-%dT%H:%i') AS `fecha`,`cm`.`porcentaje_comision` AS `porcentaje_comision`,round(coalesce(`cm`.`precio_servicio_comision`,`s`.`precio_servicio`) * (coalesce(`cm`.`porcentaje_comision`,10.00) / 100),2) AS `monto_comision` from (((((((`servicio_mecanico` `sm` join `servicios` `s` on(`sm`.`servicio_id` = `s`.`id_servicio`)) left join `mecanicos` `m` on(`sm`.`mecanico_cedula` = `m`.`cedula_mecanico`)) left join `ordenes_venta` `ov` on(`sm`.`orden_venta_id` = `ov`.`id_orden_venta`)) left join `bitacora_vehiculo` `bv` on(`sm`.`id_servicio_mecanico` = `bv`.`servicio_mecanico_id`)) left join `cliente` `c` on(coalesce(`sm`.`cliente_cedula`,`ov`.`cliente_cedula`) = `c`.`identificador_cliente`)) left join `vehiculos` `v` on(coalesce(`sm`.`vehiculo_placa`,`bv`.`vehiculo_placa`) = `v`.`placa_vehiculo`)) left join `comisiones_mecanico` `cm` on(`cm`.`servicio_mecanico_id` = `sm`.`id_servicio_mecanico`)) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!50001 DROP VIEW IF EXISTS `vw_stock_detalle`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_general_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */

/*!50001 VIEW `vw_stock_detalle` AS select `i`.`producto_codigo` AS `producto_codigo`,`i`.`sucursal_id` AS `sucursal_id`,`i`.`stock` AS `stock`,`i`.`stock_minimo` AS `stock_minimo`,`i`.`ubicacion_stock` AS `ubicacion_stock`,`i`.`updated_at` AS `updated_at`,`p`.`nombre_producto` AS `producto_nombre`,`p`.`codigo` AS `codigo`,`p`.`precio_producto` AS `precio`,`p`.`categoria` AS `categoria_nombre`,`s`.`nombre_sucursal` AS `sucursal_nombre`,`i`.`ubicacion_stock` AS `ubicacion` from ((`stock` `i` join `productos` `p` on(`i`.`producto_codigo` = `p`.`codigo`)) left join `sucursales` `s` on(`i`.`sucursal_id` = `s`.`id_sucursal`)) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;


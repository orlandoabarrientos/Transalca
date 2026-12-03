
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


DROP TABLE IF EXISTS `bitacora`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `bitacora` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) NOT NULL,
  `accion` varchar(50) NOT NULL,
  `modulo` varchar(100) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `ip` varchar(45) DEFAULT NULL,
  `fecha` timestamp NOT NULL DEFAULT current_timestamp(),
  `respaldo` tinyint(1) DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `bitacora_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=190 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `bitacora` WRITE;
/*!40000 ALTER TABLE `bitacora` DISABLE KEYS */;
INSERT INTO `bitacora` (`id`, `usuario_id`, `accion`, `modulo`, `descripcion`, `ip`, `fecha`) VALUES (1,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-04-30 04:33:14'),(2,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-04-30 04:35:04'),(3,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-04-30 04:35:38'),(5,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-01 00:03:26'),(6,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-01 00:03:42'),(7,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-01 01:36:21'),(8,4,'LOGIN','AUTH','Inicio de sesion: orlandoabarrientos@gmail.com','127.0.0.1','2026-05-01 01:37:12'),(9,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-01 01:37:23'),(10,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-01 01:37:35'),(11,4,'LOGIN','AUTH','Inicio de sesion: orlandoabarrientos@gmail.com','127.0.0.1','2026-05-01 01:37:45'),(12,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-01 01:38:09'),(13,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-01 01:38:31'),(14,4,'LOGIN','AUTH','Inicio de sesion: orlandoabarrientos@gmail.com','127.0.0.1','2026-05-01 01:38:40'),(15,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-01 01:42:24'),(16,1,'CREAR','CATEGORIAS','Categoria creada: TestCat0507224100','127.0.0.1','2026-05-08 02:41:00'),(17,1,'CREAR','MARCAS','Marca creada: TestBrand0507224100','127.0.0.1','2026-05-08 02:41:00'),(18,1,'CREAR','PROVEEDORES','Proveedor creado: Proveedor 0507224100','127.0.0.1','2026-05-08 02:41:00'),(19,1,'CREAR','SERVICIOS','Servicio creado: Servicio 0507224100','127.0.0.1','2026-05-08 02:41:00'),(20,1,'CREAR','PRODUCTOS','Producto creado: Producto 0507224100','127.0.0.1','2026-05-08 02:41:00'),(21,1,'CREAR','USUARIOS','Usuario creado: Usuario Prueba','127.0.0.1','2026-05-08 02:41:01'),(22,1,'CREAR','INVENTARIO','Orden de compra creada ID: 1','127.0.0.1','2026-05-08 02:41:01'),(23,1,'CREAR','MECANICOS','Mecanico creado: V-07224157','127.0.0.1','2026-05-08 02:41:57'),(24,1,'CREAR','SERVICIOS','Servicio creado: Servicio afahcceccj','127.0.0.1','2026-05-08 02:42:29'),(25,1,'CREAR','MECANICOS','Mecanico creado: V-07224236','127.0.0.1','2026-05-08 02:42:30'),(26,1,'CREAR','ROLES','Rol creado: Supervisor afahcceccj','127.0.0.1','2026-05-08 02:42:30'),(27,1,'CREAR','SERVICIO_MECANICO','Registro servicio mecanico ID: 1','127.0.0.1','2026-05-08 02:42:30'),(28,1,'CREAR','CATEGORIAS','Categoria creada: Cat afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(29,1,'CREAR','MARCAS','Marca creada: Marca afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(30,1,'CREAR','PROVEEDORES','Proveedor creado: Proveedor afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(31,1,'CREAR','SERVICIOS','Servicio creado: Servicio afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(32,1,'CREAR','PRODUCTOS','Producto creado: Producto afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(33,1,'CREAR','MECANICOS','Mecanico creado: V-07224351','127.0.0.1','2026-05-08 02:43:38'),(34,1,'CREAR','ROLES','Rol creado: Rol afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(35,1,'CREAR','USUARIOS','Usuario creado: Lucia Usuario','127.0.0.1','2026-05-08 02:43:38'),(36,1,'CREAR','PROMOCIONES','Promocion creada: Promo afahcceddi','127.0.0.1','2026-05-08 02:43:38'),(37,1,'CREAR','SERVICIO_MECANICO','Registro servicio mecanico ID: 2','127.0.0.1','2026-05-08 02:43:38'),(38,1,'CREAR','INVENTARIO','Orden de compra creada ID: 2','127.0.0.1','2026-05-08 02:43:38'),(39,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','10.2.0.2','2026-05-08 03:10:23'),(40,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-18 04:19:10'),(41,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-18 04:19:40'),(42,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-18 04:19:50'),(43,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-18 04:20:47'),(44,1,'CREAR','ORDENES','Orden de venta creada ID: 1','127.0.0.1','2026-05-18 04:33:01'),(45,1,'CREAR','SERVICIO_MECANICO','Registro servicio mecanico ID: 3','127.0.0.1','2026-05-18 04:35:49'),(46,1,'MODIFICAR','PROMOCIONES','Promocion modificada ID: 1','127.0.0.1','2026-05-18 04:37:09'),(47,1,'MODIFICAR','PROMOCIONES','Promocion modificada ID: 1','127.0.0.1','2026-05-18 04:37:25'),(48,1,'CREAR','PRODUCTOS','Producto creado: Producto prueba','127.0.0.1','2026-05-18 05:18:50'),(49,1,'MODIFICAR','PRODUCTOS','Estado producto cambiado: CODX1779081530','127.0.0.1','2026-05-18 05:18:50'),(50,1,'CREAR','SERVICIOS','Servicio creado: Servicio prueba','127.0.0.1','2026-05-18 05:18:50'),(51,1,'ELIMINAR','SERVICIOS','Servicio desactivado ID: 10','127.0.0.1','2026-05-18 05:18:50'),(52,1,'CREAR','PROMOCIONES','Promocion creada: ded','127.0.0.1','2026-05-21 02:47:42'),(53,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-21 03:04:51'),(54,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-21 03:04:52'),(55,1,'MODIFICAR','PAGOS','Pago aprobado comprobante ID: 1','127.0.0.1','2026-05-21 03:13:52'),(56,1,'MODIFICAR','PROMOCIONES','Promocion modificada ID: 2','127.0.0.1','2026-05-21 03:14:10'),(57,1,'CREAR','ORDENES','Orden de venta creada ID: 2','127.0.0.1','2026-05-21 06:08:02'),(58,1,'MODIFICAR','PRODUCTOS','Estado producto cambiado: COD0507224100','127.0.0.1','2026-05-22 05:57:16'),(59,1,'MODIFICAR','PRODUCTOS','Estado producto cambiado: PC0507224338','127.0.0.1','2026-05-22 06:32:49'),(60,1,'ELIMINAR','CATEGORIAS','Categoria desactivada: Baterias','127.0.0.1','2026-05-22 06:33:01'),(61,1,'ELIMINAR','CATEGORIAS','Categoria desactivada: Cat afahcceddi','127.0.0.1','2026-05-22 06:43:03'),(62,1,'MODIFICAR','CREDITO','Fechas de credito actualizadas orden: 3','127.0.0.1','2026-05-29 06:40:53'),(63,1,'MODIFICAR','CREDITO','Credito pagado orden: 3','127.0.0.1','2026-05-29 06:40:53'),(64,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-05-29 07:02:05'),(65,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-05-29 07:02:16'),(66,1,'MODIFICAR','PAGOS','Pago rechazado comprobante ID: 2','127.0.0.1','2026-05-29 07:05:17'),(67,1,'MODIFICAR','CREDITO','Abono registrado orden: 5','127.0.0.1','2026-05-29 07:47:59'),(68,1,'MODIFICAR','CREDITO','Abono registrado orden: 6','127.0.0.1','2026-05-29 07:50:02'),(69,1,'MODIFICAR','CREDITO','Crédito pagado orden: 6','127.0.0.1','2026-05-29 07:50:02'),(70,1,'CREAR','CREDITO','Crédito registrado para la empresa J-55656666-5 por $777777.00','127.0.0.1','2026-05-29 08:15:01'),(71,1,'MODIFICAR','CREDITO','Abono registrado orden: 8','127.0.0.1','2026-05-29 08:15:29'),(72,1,'MODIFICAR','CREDITO','Abono registrado orden: 8','127.0.0.1','2026-05-29 08:15:46'),(73,1,'CREAR','PROMOCIONES','Promocion creada: dede','127.0.0.1','2026-06-02 21:35:32'),(74,1,'CREAR','PRODUCTOS','Producto creado: dede','127.0.0.1','2026-06-02 21:37:09'),(75,1,'CREAR','METODOS_PAGO','Método de pago creado: dede','127.0.0.1','2026-06-02 21:37:41'),(76,1,'CREAR','SERVICIO_MECANICO','Registro servicio mecanico ID: 5','127.0.0.1','2026-06-02 22:13:58'),(77,1,'CREAR','ORDEN_COMPRA','Orden de compra registrada ID: 1 para el proveedor J-50722410-0','127.0.0.1','2026-06-02 23:38:42'),(78,1,'MODIFICAR','ORDEN_COMPRA','Orden de compra ID 1 marcada como COMPRADA. Stock sumado.','127.0.0.1','2026-06-02 23:43:11'),(79,1,'MODIFICAR','TASAS_CAMBIO','Tasa modificada ID: 11','127.0.0.1','2026-06-03 05:43:36'),(80,1,'MODIFICAR','TASAS_CAMBIO','Tasa modificada ID: 11','127.0.0.1','2026-06-03 05:44:06'),(81,1,'ELIMINAR','SERVICIOS','Servicio desactivado ID: 17','127.0.0.1','2026-06-03 06:00:40'),(82,1,'CREAR','SERVICIOS','Servicio creado: ALINEACION AUTO GRA.','127.0.0.1','2026-06-03 06:00:52'),(83,1,'CREAR','SERVICIOS','Servicio creado: ALINEACION AUTO GRA.','127.0.0.1','2026-06-03 06:00:52'),(84,1,'ELIMINAR','SERVICIOS','Servicio desactivado ID: 17','127.0.0.1','2026-06-03 06:01:08'),(85,1,'ELIMINAR','SERVICIOS','Servicio desactivado ID: 21','127.0.0.1','2026-06-03 06:02:00'),(86,1,'MODIFICAR','PROVEEDORES','Estado proveedor cambiado: J-50722434-9','127.0.0.1','2026-06-03 06:04:36'),(87,1,'CREAR','PROVEEDORES','Proveedor creado: Proveedor afahcceddi','127.0.0.1','2026-06-03 06:04:46'),(88,1,'ELIMINAR','SERVICIOS','Servicio desactivado ID: 16','127.0.0.1','2026-06-03 06:05:06'),(89,1,'LEER','ESCANER','QR escaneado ID: 1 | Modo: factura_validada','127.0.0.1','2026-06-03 06:24:20'),(90,1,'MODIFICAR','SERVICIO_MECANICO','Servicio mecanico modificado ID: 5','127.0.0.1','2026-06-03 07:23:16'),(91,1,'MODIFICAR','SERVICIO_MECANICO','Servicio mecanico modificado ID: 5','127.0.0.1','2026-06-03 07:23:31'),(92,1,'CREAR','QR','QR creado ID: 4','127.0.0.1','2026-06-03 14:51:02'),(93,1,'ELIMINAR','QR','QR desactivado ID: 4','127.0.0.1','2026-06-03 14:51:13'),(94,1,'ELIMINAR','QR','QR desactivado ID: 3','127.0.0.1','2026-06-03 14:51:15'),(95,1,'ELIMINAR','QR','QR desactivado ID: 2','127.0.0.1','2026-06-03 14:51:17'),(96,1,'ELIMINAR','QR','QR desactivado ID: 1','127.0.0.1','2026-06-03 14:51:19'),(97,1,'CREAR','QR','QR creado ID: 5','127.0.0.1','2026-06-03 14:51:33'),(98,1,'LEER','ESCANER','QR escaneado ID: 5 | Modo: factura_invalida','127.0.0.1','2026-06-03 14:53:01'),(99,1,'MODIFICAR','ESCANER','Solicitud validacion ID 1 respondida como aprobar','127.0.0.1','2026-06-03 14:53:28'),(100,1,'LEER','ESCANER','QR escaneado ID: 5 | Modo: factura_invalida','127.0.0.1','2026-06-03 14:53:57'),(101,1,'LEER','ESCANER','QR escaneado ID: 6 | Modo: factura_validada','127.0.0.1','2026-06-03 14:55:42'),(102,1,'CREAR','ORDENES','Orden de venta creada ID: 9','127.0.0.1','2026-06-03 15:39:55'),(103,1,'MODIFICAR','METODOS_PAGO','Método de pago modificado: dede','127.0.0.1','2026-06-03 16:02:17'),(104,1,'MODIFICAR','METODOS_PAGO','Método de pago modificado: Pago movil','127.0.0.1','2026-06-03 16:28:28'),(105,1,'MODIFICAR','METODOS_PAGO','Método de pago modificado: pago_movil','127.0.0.1','2026-06-03 16:31:55'),(106,1,'MODIFICAR','METODOS_PAGO','Método de pago modificado: pago_movil','127.0.0.1','2026-06-03 16:32:39'),(107,1,'CREAR','QR','QR creado ID: 8','127.0.0.1','2026-06-03 16:38:09'),(108,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_info','127.0.0.1','2026-06-03 16:39:07'),(109,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_info','127.0.0.1','2026-06-03 16:40:41'),(110,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_directa_aplicada','127.0.0.1','2026-06-03 16:47:49'),(111,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: qr_sin_utilidad','127.0.0.1','2026-06-03 16:58:43'),(112,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_directa_aplicada','127.0.0.1','2026-06-03 16:59:09'),(113,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: qr_sin_utilidad','127.0.0.1','2026-06-03 17:00:54'),(114,1,'MODIFICAR','QR','QR modificado ID: 8','127.0.0.1','2026-06-03 17:01:06'),(115,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_directa_aplicada','127.0.0.1','2026-06-03 17:01:36'),(116,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: qr_sin_utilidad','127.0.0.1','2026-06-03 17:01:45'),(117,1,'MODIFICAR','QR','QR modificado ID: 8','127.0.0.1','2026-06-03 17:01:50'),(118,1,'LEER','ESCANER','QR escaneado ID: 8 | Modo: promocion_directa_aplicada','127.0.0.1','2026-06-03 17:01:57'),(119,1,'CREAR','TASA_CAMBIO','Tasa de cambio creada ID: 12','127.0.0.1','2026-06-06 00:29:15'),(120,1,'CREAR','TASA_CAMBIO','Tasa de cambio creada ID: 13','127.0.0.1','2026-06-06 20:01:09'),(121,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-06-06 20:51:08'),(122,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-06-06 20:51:11'),(123,1,'LOGOUT','AUTH','Cierre de sesion','127.0.0.1','2026-06-06 20:51:14'),(124,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-06-06 20:52:32'),(125,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-06-10 20:42:35'),(126,1,'CREAR','TASA_CAMBIO','Tasa de cambio creada ID: 16','127.0.0.1','2026-06-10 20:43:24'),(127,1,'CREAR','ORDENES','Orden creada ID: 12 para cliente: V-00000000','127.0.0.1','2026-06-10 21:09:31'),(128,1,'CREAR','PAGOS','Comprobante de pago subido orden ID: 12','127.0.0.1','2026-06-10 21:09:31'),(129,1,'CREAR','QR','Codigo QR creado: factura','127.0.0.1','2026-06-10 21:09:31'),(130,1,'CREAR','VEHICULOS','Vehiculo registrado placa: DADADA','127.0.0.1','2026-06-10 22:24:01'),(131,1,'CREAR','VEHICULOS','Vehiculo registrado placa: DEDED','127.0.0.1','2026-06-10 22:24:32'),(132,1,'LOGIN','AUTH','Inicio de sesion: admin@transalca.com','127.0.0.1','2026-06-11 03:28:46'),(133,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:28:56'),(134,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:36:54'),(135,1,'CREAR','VEHICULOS','Registro de servicio para placa: AB123CD','127.0.0.1','2026-06-11 03:39:05'),(136,1,'CREAR','VEHICULOS','Registro de servicio para placa: DADADA','127.0.0.1','2026-06-11 03:39:05'),(137,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:39:36'),(138,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:41:03'),(139,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:43:27'),(140,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:45:40'),(141,1,'MODIFICAR','TASA_CAMBIO','Tasa de cambio modificada ID: 16','127.0.0.1','2026-06-11 03:54:28'),(142,4,'CREAR','ORDENES','Orden creada ID: 13 para cliente: 30396029','127.0.0.1','2026-06-11 06:14:42'),(143,4,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 10)','127.0.0.1','2026-06-11 06:14:42'),(144,4,'CREAR','QR','Codigo QR creado: factura','127.0.0.1','2026-06-11 06:14:42'),(145,1,'CREAR','PAGOS','Comprobante de pago subido orden ID: 13','127.0.0.1','2026-06-11 06:14:43'),(146,1,'aceptado','PAGOS','Comprobante de pago orden ID: 13 Estado: verificado','127.0.0.1','2026-06-11 06:15:22'),(147,1,'MODIFICAR','ORDENES','Orden modificada ID: 13','127.0.0.1','2026-06-11 06:15:22'),(148,1,'CREAR','COMISIONES','Comision registrada servicio-mecanico: 7','127.0.0.1','2026-06-11 06:15:22'),(149,1,'CREAR','VEHICULOS','Registro de servicio para placa: AB123CD','127.0.0.1','2026-06-11 06:15:22'),(150,1,'CREAR','VEHICULOS','Registro de servicio para placa: AB123CD','127.0.0.1','2026-06-11 06:16:10'),(151,4,'CREAR','VEHICULOS','Vehiculo registrado placa: TEST99X','127.0.0.1','2026-06-11 06:17:13'),(152,4,'CREAR','TICKETS','Ticket creado ID: 3','127.0.0.1','2026-06-11 06:17:13'),(153,4,'CREAR','TICKETS','Ticket creado ID: 4','127.0.0.1','2026-06-11 06:17:14'),(154,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 11)','127.0.0.1','2026-06-11 06:17:14'),(155,1,'CREAR','ORDENES','Orden creada ID: 14 para cliente: J-55656666-5','127.0.0.1','2026-06-11 06:17:58'),(156,1,'CREAR','CREDITO','Credito registrado orden: 14','127.0.0.1','2026-06-11 06:17:58'),(157,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 1)','127.0.0.1','2026-06-11 06:17:58'),(158,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 1)','127.0.0.1','2026-06-11 06:17:59'),(159,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 11)','127.0.0.1','2026-06-11 06:18:00'),(160,1,'CREAR','ORDENES','Orden creada ID: 15 para cliente: J-55656666-5','127.0.0.1','2026-06-11 06:19:53'),(161,1,'CREAR','CREDITO','Credito registrado orden: 15','127.0.0.1','2026-06-11 06:19:53'),(162,1,'CREAR','CREDITO','Abono registrado credito: 5 por $40.00','127.0.0.1','2026-06-11 06:19:54'),(163,1,'CREAR','CREDITO','Abono registrado credito: 5 por $60.00','127.0.0.1','2026-06-11 06:19:54'),(164,1,'MODIFICAR','CREDITO','Credito pagado orden: 15','127.0.0.1','2026-06-11 06:19:54'),(165,4,'CREAR','ORDENES','Orden registrada ID: 16','127.0.0.1','2026-06-11 07:00:35'),(166,4,'CREAR','QR','Codigo QR creado: factura','127.0.0.1','2026-06-11 07:00:35'),(167,1,'CREAR','PAGOS','Comprobante de pago registrado orden ID: 16','127.0.0.1','2026-06-11 07:00:35'),(168,1,'MODIFICAR','ESCANER','Solicitud validacion ID 3 respondida como aprobada','127.0.0.1','2026-06-11 07:00:35'),(169,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 9)','127.0.0.1','2026-06-11 07:00:35'),(170,1,'MODIFICAR','ORDENES','Orden modificada ID: 16','127.0.0.1','2026-06-11 07:00:35'),(171,1,'aceptado','PAGOS','Comprobante de pago orden ID: 16 Estado: verificado','127.0.0.1','2026-06-11 07:00:35'),(172,1,'MODIFICAR','ORDENES','Orden modificada ID: 16','127.0.0.1','2026-06-11 07:00:35'),(173,1,'MODIFICAR','INVENTARIO','Inventario modificado: BAT-000016 (nueva cantidad: 11)','127.0.0.1','2026-06-11 07:00:35'),(174,1,'MODIFICAR','ORDENES','Orden modificada ID: 16','127.0.0.1','2026-06-11 07:00:35'),(175,1,'MODIFICAR','ORDENES','Orden modificada ID: 16','127.0.0.1','2026-06-11 07:00:35'),(176,4,'CREAR','ORDENES','Orden registrada ID: 17','127.0.0.1','2026-06-11 07:00:35'),(177,4,'CREAR','QR','Codigo QR creado: factura','127.0.0.1','2026-06-11 07:00:35'),(178,1,'CREAR','PAGOS','Comprobante de pago registrado orden ID: 17','127.0.0.1','2026-06-11 07:00:35'),(179,1,'rechazado','PAGOS','Comprobante de pago orden ID: 17 Estado: rechazado','127.0.0.1','2026-06-11 07:00:35'),(180,1,'MODIFICAR','ORDENES','Orden modificada ID: 17','127.0.0.1','2026-06-11 07:00:35'),(181,1,'CREAR','ORDEN_COMPRA','Orden de compra creada ID: 2','127.0.0.1','2026-06-11 07:01:22'),(182,1,'MODIFICAR','ORDEN_COMPRA','Orden de compra modificada ID: 2','127.0.0.1','2026-06-11 07:01:22'),(183,1,'CREAR','CLIENTES','Cliente registrado: V-99887766','127.0.0.1','2026-06-11 07:01:22'),(184,1,'CREAR','CLIENTES','Cliente registrado: J-99887766-1','127.0.0.1','2026-06-11 07:01:22'),(185,1,'CREAR','EMPRESAS','Empresa registrada id cliente: 17','127.0.0.1','2026-06-11 07:01:22'),(186,1,'CREAR','SERVICIOS','Servicio creado: Servicio E2E 002','127.0.0.1','2026-06-11 07:01:22'),(187,4,'CREAR','TICKETS','Ticket creado ID: 5','127.0.0.1','2026-06-11 07:01:22'),(188,1,'MODIFICAR','TICKETS','Ticket modificado ID: 5','127.0.0.1','2026-06-11 07:01:22'),(189,1,'CREAR','TICKETS','Respuesta a ticket registrada para ticket ID: 5','127.0.0.1','2026-06-11 07:01:22');
/*!40000 ALTER TABLE `bitacora` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `permisos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `permisos` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `rol_id` int(11) NOT NULL,
  `modulo` varchar(100) NOT NULL,
  `crear` tinyint(1) DEFAULT 0,
  `leer` tinyint(1) DEFAULT 0,
  `actualizar` tinyint(1) DEFAULT 0,
  `eliminar` tinyint(1) DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_rol_modulo` (`rol_id`,`modulo`),
  CONSTRAINT `permisos_ibfk_1` FOREIGN KEY (`rol_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=74 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `permisos` WRITE;
/*!40000 ALTER TABLE `permisos` DISABLE KEYS */;
INSERT INTO `permisos` VALUES (407,1,'dashboard',1,1,1,1),(408,6,'dashboard',1,1,1,1),(409,2,'dashboard',0,1,0,0),(410,1,'clientes',1,1,1,1),(411,6,'clientes',1,1,1,1),(412,2,'clientes',1,1,1,0),(413,1,'empresas',1,1,1,1),(414,6,'empresas',1,1,1,1),(415,2,'empresas',1,1,1,0),(416,1,'productos',1,1,1,1),(417,6,'productos',1,1,1,1),(418,2,'productos',0,1,0,0),(419,1,'categorias',1,1,1,1),(420,6,'categorias',1,1,1,1),(421,2,'categorias',0,1,0,0),(422,1,'marcas',1,1,1,1),(423,6,'marcas',1,1,1,1),(424,2,'marcas',0,1,0,0),(425,1,'proveedores',1,1,1,1),(426,6,'proveedores',1,1,1,1),(427,1,'orden_compra',1,1,1,1),(428,6,'orden_compra',1,1,1,1),(429,1,'stock',1,1,1,1),(430,6,'stock',1,1,1,1),(431,2,'stock',0,1,0,0),(432,1,'sucursales',1,1,1,1),(433,6,'sucursales',1,1,1,0),(434,2,'sucursales',0,1,0,0),(435,1,'servicios',1,1,1,1),(436,6,'servicios',1,1,1,1),(437,2,'servicios',0,1,0,0),(438,1,'servicio_mecanico',1,1,1,1),(439,6,'servicio_mecanico',1,1,1,1),(440,2,'servicio_mecanico',1,1,1,0),(441,1,'tickets',1,1,1,1),(442,6,'tickets',1,1,1,1),(443,1,'mecanicos',1,1,1,1),(444,6,'mecanicos',1,1,1,1),(445,1,'bitacora_vehiculo',1,1,1,1),(446,6,'bitacora_vehiculo',1,1,1,1),(447,2,'bitacora_vehiculo',1,1,1,0),(448,1,'creditos',1,1,1,1),(449,6,'creditos',1,1,1,1),(450,2,'creditos',1,1,1,0),(451,1,'pagos',1,1,1,1),(452,6,'pagos',1,1,1,1),(453,2,'pagos',1,1,1,0),(454,1,'metodos_pago',1,1,1,1),(455,6,'metodos_pago',1,1,1,0),(456,2,'metodos_pago',0,1,0,0),(457,1,'promociones',1,1,1,1),(458,6,'promociones',1,1,1,1),(459,2,'promociones',0,1,0,0),(460,1,'usuarios',1,1,1,1),(461,1,'roles',1,1,1,1),(462,1,'qr',1,1,1,1),(463,6,'qr',1,1,1,1),(464,2,'qr',0,1,0,0),(465,1,'escaner',1,1,1,1),(466,6,'escaner',1,1,1,1),(467,2,'escaner',1,1,1,0),(468,1,'tasas_avanzadas',1,1,1,1),(469,6,'tasas_avanzadas',1,1,1,0),(470,2,'tasas_avanzadas',0,1,0,0),(471,1,'ordenes',1,1,1,1),(472,6,'ordenes',1,1,1,1),(473,2,'ordenes',1,1,1,0),(474,1,'reportes',1,1,1,1),(475,6,'reportes',1,1,1,1),(476,2,'reportes',0,1,0,0),(477,1,'reportes_estadisticos',1,1,1,1),(478,6,'reportes_estadisticos',1,1,1,1),(479,1,'bitacora',1,1,1,1),(480,6,'bitacora',1,1,1,0),(481,1,'respaldos',1,1,1,1),(482,1,'perfil',1,1,1,1),(483,6,'perfil',1,1,1,1),(484,2,'perfil',0,1,1,0),(485,1,'guia',1,1,1,1),(486,6,'guia',1,1,1,1),(487,2,'guia',0,1,0,0),(488,1,'vehiculos',1,1,1,1),(489,6,'vehiculos',1,1,1,1),(490,2,'vehiculos',1,1,1,0),(491,1,'comisiones',1,1,1,1),(492,6,'comisiones',1,1,1,0),(493,1,'notificaciones',1,1,1,1),(494,6,'notificaciones',1,1,1,1),(495,2,'notificaciones',0,1,1,0),(496,1,'filtros',1,1,1,1),(497,6,'filtros',1,1,1,1),(498,1,'mantenimiento',1,1,1,1),(499,5,'modulos',1,1,1,1),(500,3,'bitacora_vehiculo',1,1,1,0),(501,3,'notificaciones',0,1,1,0),(502,3,'tickets',1,1,0,0),(503,3,'vehiculos',1,1,1,0),(504,3,'perfil',0,1,1,0),(505,4,'bitacora_vehiculo',1,1,1,0),(506,4,'comisiones',0,1,0,0),(507,4,'mecanicos',0,1,0,0),(508,4,'notificaciones',0,1,1,0),(509,4,'ordenes',0,1,0,0),(510,4,'servicios',0,1,0,0),(511,4,'servicio_mecanico',0,1,1,0),(512,4,'tickets',0,1,1,0),(513,4,'vehiculos',0,1,0,0),(514,4,'perfil',0,1,1,0),(515,5,'dashboard',1,1,1,1),(516,5,'clientes',1,1,1,1),(517,5,'empresas',1,1,1,1),(518,5,'productos',1,1,1,1),(519,5,'categorias',1,1,1,1),(520,5,'marcas',1,1,1,1),(521,5,'proveedores',1,1,1,1),(522,5,'orden_compra',1,1,1,1),(523,5,'stock',1,1,1,1),(524,5,'sucursales',1,1,1,1),(525,5,'servicios',1,1,1,1),(526,5,'servicio_mecanico',1,1,1,1),(527,5,'tickets',1,1,1,1),(528,5,'mecanicos',1,1,1,1),(529,5,'bitacora_vehiculo',1,1,1,1),(530,5,'creditos',1,1,1,1),(531,5,'pagos',1,1,1,1),(532,5,'metodos_pago',1,1,1,1),(533,5,'promociones',1,1,1,1),(534,5,'usuarios',1,1,1,1),(535,5,'roles',1,1,1,1),(536,5,'qr',1,1,1,1),(537,5,'escaner',1,1,1,1),(538,5,'tasas_avanzadas',1,1,1,1),(539,5,'ordenes',1,1,1,1),(540,5,'reportes',1,1,1,1),(541,5,'reportes_estadisticos',1,1,1,1),(542,5,'bitacora',1,1,1,1),(543,5,'respaldos',1,1,1,1),(544,5,'perfil',1,1,1,1),(545,5,'guia',1,1,1,1),(546,5,'vehiculos',1,1,1,1),(547,5,'comisiones',1,1,1,1),(548,5,'notificaciones',1,1,1,1),(549,5,'filtros',1,1,1,1),(550,5,'mantenimiento',1,1,1,1);
/*!40000 ALTER TABLE `permisos` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `roles` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) DEFAULT NULL,
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'Administrador','Acceso total a la operacion del negocio',1,'2026-04-30 04:16:33'),(2,'Vendedor','Ventas, clientes, pagos y consulta de inventario',1,'2026-04-30 04:16:33'),(3,'Cliente','Acceso al portal de compras',1,'2026-04-30 04:16:33'),(4,'Mecanico','Acceso a servicios asignados y comisiones',1,'2026-04-30 04:16:33'),(5,'Superusuario','Acceso total al sistema, unico con gestion de modulos',1,'2026-05-25 12:00:00'),(6,'Encargado','Gestion operativa de la tienda sin administracion de usuarios ni del sistema',1,'2026-05-25 12:00:00');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_roles_insert` AFTER INSERT ON `roles` FOR EACH ROW BEGIN
        INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'ROLES', CONCAT('Rol creado: ', NEW.nombre), COALESCE(@current_ip, '127.0.0.1'));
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
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_roles_update` AFTER UPDATE ON `roles` FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'ROLES', CONCAT('Rol desactivado: ', NEW.nombre), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'ROLES', CONCAT('Rol modificado: ', OLD.nombre, ' -> ', NEW.nombre), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;


DROP TABLE IF EXISTS `tokens_recuperacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `tokens_recuperacion` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) NOT NULL,
  `token` varchar(255) NOT NULL,
  `expira` datetime NOT NULL,
  `usado` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `tokens_recuperacion_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `tokens_recuperacion` WRITE;
/*!40000 ALTER TABLE `tokens_recuperacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `tokens_recuperacion` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `usuario_rol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `usuario_rol` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) NOT NULL,
  `rol_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_usuario_rol` (`usuario_id`,`rol_id`),
  KEY `rol_id` (`rol_id`),
  CONSTRAINT `usuario_rol_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE,
  CONSTRAINT `usuario_rol_ibfk_2` FOREIGN KEY (`rol_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `usuario_rol` WRITE;
/*!40000 ALTER TABLE `usuario_rol` DISABLE KEYS */;
INSERT INTO `usuario_rol` VALUES (1,1,1),(4,4,3),(6,7,7);
/*!40000 ALTER TABLE `usuario_rol` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `usuarios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `apellido` varchar(100) NOT NULL,
  `cedula` varchar(20) NOT NULL,
  `cedula_prefijo` varchar(2) DEFAULT NULL,
  `email` varchar(150) NOT NULL,
  `telefono` varchar(20) NOT NULL,
  `direccion` text DEFAULT NULL,
  `password_hash` varchar(255) NOT NULL,
  `tipo` varchar(20) NOT NULL DEFAULT 'cliente',
  `foto_perfil` varchar(255) DEFAULT 'default.png',
  `estado` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `cedula` (`cedula`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `usuarios` WRITE;
/*!40000 ALTER TABLE `usuarios` DISABLE KEYS */;
INSERT INTO `usuarios` VALUES (1,'Admin','Sistema','V-00000000','V','admin@transalca.com','0424-0000000','Oficina Principal','scrypt:32768:8:1$NP7iU10YgSPJPmAh$a2320143ce75e7daa2bf829c27fde8a333c63b4f7b39ebd454d526818ae66be465d09334da3fd829335a11f6a7ff2ef3281c89929f965754d79d22a5f74d8f37','empleado','user_1_1780439124.webp',1,'2026-04-30 04:16:34','2026-06-02 22:25:24'),(4,'Orlando','Barrientos','30396029','V','orlandoabarrientos@gmail.com','04122397209','','scrypt:32768:8:1$68Kr0drnjC2wTNd6$b8eac837132f34bebeb3290e69c00855df6785d8ae3af6b0293111c1413cdf4ceab80db2161414f8509389408724d063c2bbc08fa2bbe485459586279fc5a4b3','cliente','default.png',1,'2026-05-01 01:36:53','2026-05-28 14:51:33'),(6,'Usuario','Prueba','V-07224102','V','user0507224100@mail.com','04121234567','Dir user','scrypt:32768:8:1$hcwaG7r3fLGZYhh1$7b584789708b8dbc83e3562c72acd3db87018d74c2b240f68d21d2379552290afa7af4f4c9745085a42f2408547b45de0937bacef12c6144a2fddc0881e466f5','empleado','default.png',1,'2026-05-08 02:41:01','2026-05-28 14:51:33'),(7,'Lucia','Usuario','V-07224352','V','u0507224338@mail.com','04121234567','Dir','scrypt:32768:8:1$wOZFdyFaCU7k04DK$3b6411f04509e6bd12f4f7a9fb0b7cc13a82bdbf7a323b046cb75473bbd4a55f2763ad3d68561524784488d8ada52968ee053d9faa6854e1af67887abe77f5c9','empleado','default.png',1,'2026-05-08 02:43:38','2026-05-28 14:51:33');
/*!40000 ALTER TABLE `usuarios` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_usuario_insert` AFTER INSERT ON `usuarios` FOR EACH ROW BEGIN
        INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
        VALUES (COALESCE(@current_usuario_id, 1), 'CREAR', 'USUARIOS', CONCAT('Usuario creado: ', NEW.nombre, ' ', NEW.apellido), COALESCE(@current_ip, '127.0.0.1'));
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
/*!50003 SET sql_mode              = 'NO_AUTO_VALUE_ON_ZERO' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_usuario_update` AFTER UPDATE ON `usuarios` FOR EACH ROW BEGIN
        IF OLD.estado = 1 AND NEW.estado = 0 THEN
            INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'ELIMINAR', 'USUARIOS', CONCAT('Usuario eliminado ID: ', NEW.id), COALESCE(@current_ip, '127.0.0.1'));
        ELSEIF OLD.estado <> NEW.estado THEN
            INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'USUARIOS', CONCAT('Estado de usuario cambiado ID: ', NEW.id), COALESCE(@current_ip, '127.0.0.1'));
        ELSE
            INSERT INTO bitacora (usuario_id, accion, modulo, descripcion, ip)
            VALUES (COALESCE(@current_usuario_id, 1), 'MODIFICAR', 'USUARIOS', CONCAT('Usuario modificado ID: ', NEW.id), COALESCE(@current_ip, '127.0.0.1'));
        END IF;
    END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Modulo G. Modulos: tabla de modulos + relaciones con permisos y bitacora
--
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `modulos`;
CREATE TABLE `modulos` (
  `id_modulo` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_modulo` varchar(100) NOT NULL,
  `titulo_modulo` varchar(150) NOT NULL,
  `descripcion_modulo` varchar(255) DEFAULT NULL,
  `ruta_modulo` varchar(150) DEFAULT NULL,
  `icono_modulo` varchar(60) NOT NULL DEFAULT 'bi bi-app',
  `grupo_modulo` varchar(60) NOT NULL DEFAULT 'Gestión',
  `orden_modulo` int(11) NOT NULL DEFAULT 0,
  `en_sidebar` tinyint(1) NOT NULL DEFAULT 1,
  `publico_modulo` tinyint(1) NOT NULL DEFAULT 0,
  `estado_modulo` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id_modulo`),
  UNIQUE KEY `uq_modulo_nombre` (`nombre_modulo`),
  UNIQUE KEY `uq_modulo_ruta` (`ruta_modulo`),
  KEY `idx_modulo_grupo_orden` (`grupo_modulo`,`orden_modulo`),
  KEY `idx_modulo_estado` (`estado_modulo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `modulos` (`nombre_modulo`,`titulo_modulo`,`ruta_modulo`,`icono_modulo`,`grupo_modulo`,`orden_modulo`,`en_sidebar`,`publico_modulo`,`estado_modulo`) VALUES
('dashboard','Dashboard','/admin/dashboard','bi bi-grid-1x2-fill','Principal',1,1,1,1),
('clientes','G. Clientes','/admin/clients','bi bi-people-fill','Gestión',1,1,0,1),
('empresas','G. Empresa','/admin/companies','bi bi-buildings-fill','Gestión',2,1,0,1),
('productos','G. Productos','/admin/products','bi bi-box-seam-fill','Gestión',3,1,0,1),
('categorias','G. Categorías','/admin/categories','bi bi-tags-fill','Gestión',4,1,0,1),
('marcas','G. Marcas','/admin/brands','bi bi-award-fill','Gestión',5,1,0,1),
('proveedores','G. Proveedores','/admin/suppliers','bi bi-truck','Gestión',6,1,0,1),
('orden_compra','G. Orden de Compra','/admin/purchase_orders','bi bi-cart-dash-fill','Gestión',7,1,0,1),
('stock','R. Stock','/admin/inventory','bi bi-archive-fill','Gestión',8,1,0,1),
('sucursales','G. Sucursales','/admin/sucursales','bi bi-building','Gestión',9,1,0,1),
('servicios','G. Servicios','/admin/services','bi bi-wrench-adjustable','Servicios',1,1,0,1),
('servicio_mecanico','G. Servicio Mecánico','/admin/service_mechanics','bi bi-tools','Servicios',2,1,0,1),
('tickets','G. Tickets Soporte','/admin/tickets','bi bi-chat-dots-fill','Servicios',3,1,0,1),
('mecanicos','G. Mecánicos','/admin/mechanics','bi bi-person-badge-fill','Servicios',4,1,0,1),
('bitacora_vehiculo','R. Bitacora Vehiculo','/admin/vehicle_log','bi bi-car-front-fill','Servicios',5,1,0,1),
('creditos','G. Crédito','/admin/credit','bi bi-receipt-cutoff','Ventas',1,1,0,1),
('pagos','G. Pagos','/admin/payments','bi bi-credit-card-2-front-fill','Ventas',2,1,0,1),
('metodos_pago','G. Métodos de Pago','/admin/payment_methods','bi bi-wallet2','Ventas',3,1,0,1),
('promociones','G. Promociones','/admin/promotions','bi bi-gift-fill','Ventas',4,1,0,1),
('usuarios','G. Usuarios','/admin/users','bi bi-people-fill','Sistema',1,1,0,1),
('roles','G. Roles','/admin/roles','bi bi-shield-lock-fill','Sistema',2,1,0,1),
('modulos','G. Módulos','/admin/modulos','bi bi-grid-3x3-gap-fill','Sistema',3,1,0,1),
('qr','G. Códigos QR','/admin/qr','bi bi-qr-code','Sistema',4,1,0,1),
('escaner','G. Escáner QR','/scanner','bi bi-upc-scan','Sistema',5,1,1,1),
('tasas_avanzadas','G. Tasa de Cambio','/admin/tasas','bi bi-currency-dollar','Análisis',1,1,0,1),
('ordenes','R. Orden de Venta','/admin/orders_sales','bi bi-cart-check-fill','Análisis',2,1,0,1),
('reportes','Reportes','/admin/reports','bi bi-file-earmark-spreadsheet-fill','Análisis',3,1,0,1),
('reportes_estadisticos','Reportes Estadísticos','/admin/report_stats','bi bi-pie-chart-fill','Análisis',4,1,0,1),
('bitacora','L. Bitácora','/admin/bitacora','bi bi-journal-text','Análisis',5,1,0,1),
('respaldos','G. Respaldos','/admin/backup','bi bi-database-fill-down','Análisis',6,1,0,1),
('perfil','G. Mi Perfil','/admin/profile','bi bi-person-circle','Análisis',7,1,1,1),
('guia','Guía','/admin/guide','bi bi-journal-bookmark-fill','Análisis',8,1,1,1),
('vehiculos','G. Vehículos',NULL,'bi bi-car-front','Gestión',20,0,0,1),
('comisiones','G. Comisiones',NULL,'bi bi-cash-coin','Ventas',20,0,0,1),
('notificaciones','Notificaciones',NULL,'bi bi-bell','Sistema',20,0,0,1),
('filtros','G. Filtros',NULL,'bi bi-funnel','Análisis',20,0,0,1),
('mantenimiento','G. Mantenimiento',NULL,'bi bi-gear','Sistema',21,0,0,1);

ALTER TABLE `permisos`
  ADD COLUMN `id_modulo` int(11) DEFAULT NULL AFTER `modulo`,
  ADD KEY `idx_permisos_modulo` (`id_modulo`),
  ADD CONSTRAINT `fk_permisos_modulo` FOREIGN KEY (`id_modulo`) REFERENCES `modulos` (`id_modulo`) ON DELETE SET NULL ON UPDATE CASCADE;

ALTER TABLE `bitacora`
  ADD COLUMN `id_modulo` int(11) DEFAULT NULL AFTER `modulo`,
  ADD KEY `idx_bitacora_modulo` (`id_modulo`),
  ADD CONSTRAINT `fk_bitacora_modulo` FOREIGN KEY (`id_modulo`) REFERENCES `modulos` (`id_modulo`) ON DELETE SET NULL ON UPDATE CASCADE;

INSERT INTO `permisos` (`rol_id`,`modulo`,`crear`,`leer`,`actualizar`,`eliminar`) VALUES
(1,'orden_compra',1,1,1,1),
(1,'servicio_mecanico',1,1,1,1),
(1,'reportes_estadisticos',0,1,0,0),
(1,'dashboard',0,1,0,0),
(1,'perfil',0,1,0,0),
(1,'guia',0,1,0,0),
(1,'escaner',1,1,1,1)
ON DUPLICATE KEY UPDATE leer = VALUES(leer);

UPDATE `permisos` p JOIN `modulos` m ON p.modulo = m.nombre_modulo SET p.id_modulo = m.id_modulo;
UPDATE `bitacora` b JOIN `modulos` m ON UPPER(m.nombre_modulo) = b.modulo SET b.id_modulo = m.id_modulo WHERE b.id_modulo IS NULL;

DELIMITER ;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_set_modulo` BEFORE INSERT ON `bitacora` FOR EACH ROW BEGIN
  IF NEW.id_modulo IS NULL THEN
    SET NEW.id_modulo = (SELECT m.id_modulo FROM modulos m WHERE UPPER(m.nombre_modulo) = UPPER(NEW.modulo) LIMIT 1);
  END IF;
END */;;
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_permisos_set_modulo` BEFORE INSERT ON `permisos` FOR EACH ROW BEGIN
  IF NEW.id_modulo IS NULL THEN
    SET NEW.id_modulo = (SELECT m.id_modulo FROM modulos m WHERE m.nombre_modulo = NEW.modulo LIMIT 1);
  END IF;
END */;;
DELIMITER ;

SET FOREIGN_KEY_CHECKS = 1;


/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;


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
  `id_modulo` int(11) DEFAULT NULL,
  `descripcion` text DEFAULT NULL,
  `ip` varchar(45) DEFAULT NULL,
  `fecha` timestamp NOT NULL DEFAULT current_timestamp(),
  `respaldo` tinyint(1) DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `idx_bitacora_modulo` (`id_modulo`),
  CONSTRAINT `bitacora_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_bitacora_modulo` FOREIGN KEY (`id_modulo`) REFERENCES `modulos` (`id_modulo`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `bitacora` WRITE;
/*!40000 ALTER TABLE `bitacora` DISABLE KEYS */;
/*!40000 ALTER TABLE `bitacora` ENABLE KEYS */;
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
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_bitacora_set_modulo` BEFORE INSERT ON `bitacora` FOR EACH ROW BEGIN
  IF NEW.id_modulo IS NULL THEN
    SET NEW.id_modulo = (SELECT m.id_modulo FROM modulos m WHERE UPPER(m.nombre_modulo) = UPPER(NEW.modulo) LIMIT 1);
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
DROP TABLE IF EXISTS `modulos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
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
) ENGINE=InnoDB AUTO_INCREMENT=38 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `modulos` WRITE;
/*!40000 ALTER TABLE `modulos` DISABLE KEYS */;
INSERT INTO `modulos` VALUES (1,'dashboard','Dashboard',NULL,'/admin/dashboard','bi bi-grid-1x2-fill','Principal',1,1,1,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(2,'clientes','G. Clientes',NULL,'/admin/clients','bi bi-people-fill','Gestión',1,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(3,'empresas','G. Empresa',NULL,'/admin/companies','bi bi-buildings-fill','Gestión',2,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(4,'productos','G. Productos',NULL,'/admin/products','bi bi-box-seam-fill','Gestión',3,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(5,'categorias','G. Categorías',NULL,'/admin/categories','bi bi-tags-fill','Gestión',4,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(6,'marcas','G. Marcas',NULL,'/admin/brands','bi bi-award-fill','Gestión',5,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(7,'proveedores','G. Proveedores',NULL,'/admin/suppliers','bi bi-truck','Gestión',6,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(8,'orden_compra','G. Orden de Compra',NULL,'/admin/purchase_orders','bi bi-cart-dash-fill','Gestión',7,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(9,'stock','R. Stock',NULL,'/admin/inventory','bi bi-archive-fill','Gestión',8,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(10,'sucursales','G. Sucursales',NULL,'/admin/sucursales','bi bi-building','Gestión',9,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(11,'servicios','G. Servicios',NULL,'/admin/services','bi bi-wrench-adjustable','Servicios',1,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(12,'servicio_mecanico','G. Servicio Mecánico',NULL,'/admin/service_mechanics','bi bi-tools','Servicios',2,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(13,'tickets','G. Tickets Soporte',NULL,'/admin/tickets','bi bi-chat-dots-fill','Servicios',3,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(14,'mecanicos','G. Mecánicos',NULL,'/admin/mechanics','bi bi-person-badge-fill','Servicios',4,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(15,'bitacora_vehiculo','R. Bitacora Vehiculo',NULL,'/admin/vehicle_log','bi bi-car-front-fill','Servicios',5,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(16,'creditos','G. Crédito',NULL,'/admin/credit','bi bi-receipt-cutoff','Ventas',1,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(17,'pagos','G. Pagos',NULL,'/admin/payments','bi bi-credit-card-2-front-fill','Ventas',2,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(18,'metodos_pago','G. Métodos de Pago',NULL,'/admin/payment_methods','bi bi-wallet2','Ventas',3,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(19,'promociones','G. Promociones',NULL,'/admin/promotions','bi bi-gift-fill','Ventas',4,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(20,'usuarios','G. Usuarios',NULL,'/admin/users','bi bi-people-fill','Sistema',1,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(21,'roles','G. Roles',NULL,'/admin/roles','bi bi-shield-lock-fill','Sistema',2,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(22,'modulos','G. Módulos',NULL,'/admin/modulos','bi bi-grid-3x3-gap-fill','Sistema',3,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(23,'qr','G. Códigos QR',NULL,'/admin/qr','bi bi-qr-code','Sistema',4,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(24,'escaner','G. Escáner QR',NULL,'/scanner','bi bi-upc-scan','Sistema',5,1,1,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(25,'tasas_avanzadas','G. Tasa de Cambio',NULL,'/admin/tasas','bi bi-currency-dollar','Análisis',1,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(26,'ordenes','R. Orden de Venta',NULL,'/admin/orders_sales','bi bi-cart-check-fill','Análisis',2,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(27,'reportes','Reportes',NULL,'/admin/reports','bi bi-file-earmark-spreadsheet-fill','Análisis',3,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(28,'reportes_estadisticos','Reportes Estadísticos',NULL,'/admin/report_stats','bi bi-pie-chart-fill','Análisis',4,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(29,'bitacora','L. Bitácora',NULL,'/admin/bitacora','bi bi-journal-text','Análisis',5,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(30,'respaldos','G. Respaldos',NULL,'/admin/backup','bi bi-database-fill-down','Análisis',6,1,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(31,'perfil','G. Mi Perfil',NULL,'/admin/profile','bi bi-person-circle','Análisis',7,1,1,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(32,'guia','Guía',NULL,'/admin/guide','bi bi-journal-bookmark-fill','Análisis',8,1,1,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(33,'vehiculos','G. Vehículos',NULL,NULL,'bi bi-car-front','Gestión',20,0,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(34,'comisiones','G. Comisiones',NULL,NULL,'bi bi-cash-coin','Ventas',20,0,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(35,'notificaciones','Notificaciones',NULL,NULL,'bi bi-bell','Sistema',20,0,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(36,'filtros','G. Filtros',NULL,NULL,'bi bi-funnel','Análisis',20,0,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12'),(37,'mantenimiento','G. Mantenimiento',NULL,NULL,'bi bi-gear','Sistema',21,0,0,1,'2026-12-02 20:46:12','2026-12-02 20:46:12');
/*!40000 ALTER TABLE `modulos` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `permisos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `permisos` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `rol_id` int(11) NOT NULL,
  `modulo` varchar(100) NOT NULL,
  `id_modulo` int(11) DEFAULT NULL,
  `crear` tinyint(1) DEFAULT 0,
  `leer` tinyint(1) DEFAULT 0,
  `actualizar` tinyint(1) DEFAULT 0,
  `eliminar` tinyint(1) DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_rol_modulo` (`rol_id`,`modulo`),
  KEY `idx_permisos_modulo` (`id_modulo`),
  CONSTRAINT `fk_permisos_modulo` FOREIGN KEY (`id_modulo`) REFERENCES `modulos` (`id_modulo`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `permisos_ibfk_1` FOREIGN KEY (`rol_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=82 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `permisos` WRITE;
/*!40000 ALTER TABLE `permisos` DISABLE KEYS */;
INSERT INTO `permisos` VALUES (407,1,'dashboard',1,1,1,1,1),(408,6,'dashboard',1,1,1,1,1),(409,2,'dashboard',1,0,1,0,0),(410,1,'clientes',2,1,1,1,1),(411,6,'clientes',2,1,1,1,1),(412,2,'clientes',2,1,1,1,0),(413,1,'empresas',3,1,1,1,1),(414,6,'empresas',3,1,1,1,1),(415,2,'empresas',3,1,1,1,0),(416,1,'productos',4,1,1,1,1),(417,6,'productos',4,1,1,1,1),(418,2,'productos',4,0,1,0,0),(419,1,'categorias',5,1,1,1,1),(420,6,'categorias',5,1,1,1,1),(421,2,'categorias',5,0,1,0,0),(422,1,'marcas',6,1,1,1,1),(423,6,'marcas',6,1,1,1,1),(424,2,'marcas',6,0,1,0,0),(425,1,'proveedores',7,1,1,1,1),(426,6,'proveedores',7,1,1,1,1),(427,1,'orden_compra',8,1,1,1,1),(428,6,'orden_compra',8,1,1,1,1),(429,1,'stock',9,1,1,1,1),(430,6,'stock',9,1,1,1,1),(431,2,'stock',9,0,1,0,0),(432,1,'sucursales',10,1,1,1,1),(433,6,'sucursales',10,1,1,1,0),(434,2,'sucursales',10,0,1,0,0),(435,1,'servicios',11,1,1,1,1),(436,6,'servicios',11,1,1,1,1),(437,2,'servicios',11,0,1,0,0),(438,1,'servicio_mecanico',12,1,1,1,1),(439,6,'servicio_mecanico',12,1,1,1,1),(440,2,'servicio_mecanico',12,1,1,1,0),(441,1,'tickets',13,1,1,1,1),(442,6,'tickets',13,1,1,1,1),(443,1,'mecanicos',14,1,1,1,1),(444,6,'mecanicos',14,1,1,1,1),(445,1,'bitacora_vehiculo',15,1,1,1,1),(446,6,'bitacora_vehiculo',15,1,1,1,1),(447,2,'bitacora_vehiculo',15,1,1,1,0),(448,1,'creditos',16,1,1,1,1),(449,6,'creditos',16,1,1,1,1),(450,2,'creditos',16,1,1,1,0),(451,1,'pagos',17,1,1,1,1),(452,6,'pagos',17,1,1,1,1),(453,2,'pagos',17,1,1,1,0),(454,1,'metodos_pago',18,1,1,1,1),(455,6,'metodos_pago',18,1,1,1,0),(456,2,'metodos_pago',18,0,1,0,0),(457,1,'promociones',19,1,1,1,1),(458,6,'promociones',19,1,1,1,1),(459,2,'promociones',19,0,1,0,0),(460,1,'usuarios',20,1,1,1,1),(461,1,'roles',21,1,1,1,1),(462,1,'qr',23,1,1,1,1),(463,6,'qr',23,1,1,1,1),(464,2,'qr',23,0,1,0,0),(465,1,'escaner',24,1,1,1,1),(466,6,'escaner',24,1,1,1,1),(467,2,'escaner',24,1,1,1,0),(468,1,'tasas_avanzadas',25,1,1,1,1),(469,6,'tasas_avanzadas',25,1,1,1,0),(470,2,'tasas_avanzadas',25,0,1,0,0),(471,1,'ordenes',26,1,1,1,1),(472,6,'ordenes',26,1,1,1,1),(473,2,'ordenes',26,1,1,1,0),(474,1,'reportes',27,1,1,1,1),(475,6,'reportes',27,1,1,1,1),(476,2,'reportes',27,0,1,0,0),(477,1,'reportes_estadisticos',28,1,1,1,1),(478,6,'reportes_estadisticos',28,1,1,1,1),(479,1,'bitacora',29,1,1,1,1),(480,6,'bitacora',29,1,1,1,0),(481,1,'respaldos',30,1,1,1,1),(482,1,'perfil',31,1,1,1,1),(483,6,'perfil',31,1,1,1,1),(484,2,'perfil',31,0,1,1,0),(485,1,'guia',32,1,1,1,1),(486,6,'guia',32,1,1,1,1),(487,2,'guia',32,0,1,0,0),(488,1,'vehiculos',33,1,1,1,1),(489,6,'vehiculos',33,1,1,1,1),(490,2,'vehiculos',33,1,1,1,0),(491,1,'comisiones',34,1,1,1,1),(492,6,'comisiones',34,1,1,1,0),(493,1,'notificaciones',35,1,1,1,1),(494,6,'notificaciones',35,1,1,1,1),(495,2,'notificaciones',35,0,1,1,0),(496,1,'filtros',36,1,1,1,1),(497,6,'filtros',36,1,1,1,1),(498,1,'mantenimiento',37,1,1,1,1),(499,5,'modulos',22,1,1,1,1),(500,3,'bitacora_vehiculo',15,1,1,1,0),(501,3,'notificaciones',35,0,1,1,0),(502,3,'tickets',13,1,1,0,0),(503,3,'vehiculos',33,1,1,1,0),(504,3,'perfil',31,0,1,1,0),(505,4,'bitacora_vehiculo',15,1,1,1,0),(506,4,'comisiones',34,0,1,0,0),(507,4,'mecanicos',14,0,1,0,0),(508,4,'notificaciones',35,0,1,1,0),(509,4,'ordenes',26,0,1,0,0),(510,4,'servicios',11,0,1,0,0),(511,4,'servicio_mecanico',12,0,1,1,0),(512,4,'tickets',13,0,1,1,0),(513,4,'vehiculos',33,0,1,0,0),(514,4,'perfil',31,0,1,1,0),(515,5,'dashboard',1,1,1,1,1),(516,5,'clientes',2,1,1,1,1),(517,5,'empresas',3,1,1,1,1),(518,5,'productos',4,1,1,1,1),(519,5,'categorias',5,1,1,1,1),(520,5,'marcas',6,1,1,1,1),(521,5,'proveedores',7,1,1,1,1),(522,5,'orden_compra',8,1,1,1,1),(523,5,'stock',9,1,1,1,1),(524,5,'sucursales',10,1,1,1,1),(525,5,'servicios',11,1,1,1,1),(526,5,'servicio_mecanico',12,1,1,1,1),(527,5,'tickets',13,1,1,1,1),(528,5,'mecanicos',14,1,1,1,1),(529,5,'bitacora_vehiculo',15,1,1,1,1),(530,5,'creditos',16,1,1,1,1),(531,5,'pagos',17,1,1,1,1),(532,5,'metodos_pago',18,1,1,1,1),(533,5,'promociones',19,1,1,1,1),(534,5,'usuarios',20,1,1,1,1),(535,5,'roles',21,1,1,1,1),(536,5,'qr',23,1,1,1,1),(537,5,'escaner',24,1,1,1,1),(538,5,'tasas_avanzadas',25,1,1,1,1),(539,5,'ordenes',26,1,1,1,1),(540,5,'reportes',27,1,1,1,1),(541,5,'reportes_estadisticos',28,1,1,1,1),(542,5,'bitacora',29,1,1,1,1),(543,5,'respaldos',30,1,1,1,1),(544,5,'perfil',31,1,1,1,1),(545,5,'guia',32,1,1,1,1),(546,5,'vehiculos',33,1,1,1,1),(547,5,'comisiones',34,1,1,1,1),(548,5,'notificaciones',35,1,1,1,1),(549,5,'filtros',36,1,1,1,1),(550,5,'mantenimiento',37,1,1,1,1);
/*!40000 ALTER TABLE `permisos` ENABLE KEYS */;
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
/*!50003 CREATE*/ /*!50003 TRIGGER `trg_permisos_set_modulo` BEFORE INSERT ON `permisos` FOR EACH ROW BEGIN
  IF NEW.id_modulo IS NULL THEN
    SET NEW.id_modulo = (SELECT m.id_modulo FROM modulos m WHERE m.nombre_modulo = NEW.modulo LIMIT 1);
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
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
INSERT INTO `usuario_rol` VALUES (1,1,1);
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
INSERT INTO `usuarios` VALUES (1,'Admin','Sistema','V-00000000','V','admin@transalca.com','0424-0000000','Oficina Principal','scrypt:32768:8:1$NP7iU10YgSPJPmAh$a2320143ce75e7daa2bf829c27fde8a333c63b4f7b39ebd454d526818ae66be465d09334da3fd829335a11f6a7ff2ef3281c89929f965754d79d22a5f74d8f37','empleado','default.png',1,'2026-04-30 04:16:34','2026-12-02 20:46:17');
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
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;


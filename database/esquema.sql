-- ============================================================================
-- PetCare Digital - esquema.sql (DDL) para MySQL 8.0.16 o superior
-- Autora: Diana María Mancera Reinosa - SENA, ficha 30336034
--
-- Crea la base de datos petcare_digital con todas sus tablas, llaves primarias,
-- llaves foráneas y restricciones CHECK.
--
-- Tablas propias del proyecto : mascotas, vacunas, desparasitaciones, citas
-- Tabla de usuarios y roles    : auth_user (la crea Django; el rol de
--                                administrador es la columna is_staff)
-- Tablas de apoyo de Django    : auth_*, django_content_type, django_admin_log,
--                                django_session
--
-- Este archivo se genera a partir de los modelos de Django (python manage.py
-- migrate crea exactamente la misma estructura). Dos formas de usarlo:
--   A) Con Django:   python manage.py migrate        (no hace falta este archivo)
--   B) Solo con SQL: ejecutar este archivo en MySQL Workbench y después
--                    python manage.py migrate --fake
-- ============================================================================

DROP DATABASE IF EXISTS petcare_digital;
CREATE DATABASE petcare_digital CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE petcare_digital;

CREATE TABLE `django_content_type` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_permission` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `name` varchar(255) NOT NULL,
  `content_type_id` integer NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_group` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `name` varchar(150) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_group_permissions` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `group_id` integer NOT NULL,
  `permission_id` integer NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_user` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) NULL,
  `is_superuser` bool NOT NULL,
  `username` varchar(150) NOT NULL UNIQUE,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` bool NOT NULL,
  `is_active` bool NOT NULL,
  `date_joined` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_user_groups` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `user_id` integer NOT NULL,
  `group_id` integer NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `auth_user_user_permissions` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `user_id` integer NOT NULL,
  `permission_id` integer NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `django_admin_log` (
  `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `action_time` datetime(6) NOT NULL,
  `user_id` integer NOT NULL,
  `content_type_id` integer NULL,
  `object_id` longtext NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint UNSIGNED NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL PRIMARY KEY,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `mascotas` (
  `id_mascota` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `id_usuario` integer NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `especie` varchar(10) NOT NULL,
  `raza` varchar(60) NOT NULL,
  `sexo` varchar(10) NOT NULL,
  `fecha_nacimiento` date NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `vacunas` (
  `id_vacuna` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `id_mascota` integer NOT NULL,
  `nombre` varchar(80) NOT NULL,
  `fecha_aplicacion` date NOT NULL,
  `fecha_proxima` date NULL,
  `observaciones` longtext NOT NULL,
  CONSTRAINT `ck_vacunas_fechas` CHECK ((`fecha_proxima` IS NULL OR `fecha_proxima` >= (`fecha_aplicacion`)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `desparasitaciones` (
  `id_desparasitacion` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `id_mascota` integer NOT NULL,
  `tipo` varchar(10) NOT NULL,
  `producto` varchar(80) NOT NULL,
  `fecha_aplicacion` date NOT NULL,
  `fecha_proxima` date NULL,
  CONSTRAINT `ck_despar_fechas` CHECK ((`fecha_proxima` IS NULL OR `fecha_proxima` >= (`fecha_aplicacion`)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `citas` (
  `id_cita` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
  `id_mascota` integer NOT NULL,
  `motivo` varchar(120) NOT NULL,
  `lugar` varchar(120) NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `estado` varchar(12) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX `django_session_expire_date_a5c62663` ON `django_session` (`expire_date`);

ALTER TABLE `django_content_type` ADD CONSTRAINT `django_content_type_app_label_model_76bd3d3b_uniq` UNIQUE (`app_label`, `model`);
ALTER TABLE `auth_permission` ADD CONSTRAINT `auth_permission_content_type_id_codename_01ab375a_uniq` UNIQUE (`content_type_id`, `codename`);
ALTER TABLE `auth_permission` ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);
ALTER TABLE `auth_group_permissions` ADD CONSTRAINT `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` UNIQUE (`group_id`, `permission_id`);
ALTER TABLE `auth_group_permissions` ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);
ALTER TABLE `auth_group_permissions` ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`);
ALTER TABLE `auth_user_groups` ADD CONSTRAINT `auth_user_groups_user_id_group_id_94350c0c_uniq` UNIQUE (`user_id`, `group_id`);
ALTER TABLE `auth_user_groups` ADD CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);
ALTER TABLE `auth_user_groups` ADD CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);
ALTER TABLE `auth_user_user_permissions` ADD CONSTRAINT `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` UNIQUE (`user_id`, `permission_id`);
ALTER TABLE `auth_user_user_permissions` ADD CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);
ALTER TABLE `auth_user_user_permissions` ADD CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`);
ALTER TABLE `django_admin_log` ADD CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);
ALTER TABLE `django_admin_log` ADD CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);
ALTER TABLE `mascotas` ADD CONSTRAINT `mascotas_id_usuario_43441751_fk_auth_user_id` FOREIGN KEY (`id_usuario`) REFERENCES `auth_user` (`id`);
ALTER TABLE `vacunas` ADD CONSTRAINT `vacunas_id_mascota_0c9196ee_fk_mascotas_id_mascota` FOREIGN KEY (`id_mascota`) REFERENCES `mascotas` (`id_mascota`);
ALTER TABLE `desparasitaciones` ADD CONSTRAINT `desparasitaciones_id_mascota_268c6d58_fk_mascotas_id_mascota` FOREIGN KEY (`id_mascota`) REFERENCES `mascotas` (`id_mascota`);
ALTER TABLE `citas` ADD CONSTRAINT `citas_id_mascota_eb11d201_fk_mascotas_id_mascota` FOREIGN KEY (`id_mascota`) REFERENCES `mascotas` (`id_mascota`);

-- ============================================================================
-- PetCare Digital - datos_prueba.sql (DML)
-- Datos ficticios para probar la aplicación. Ejecutar DESPUÉS de crear las tablas
-- (python manage.py migrate, o esquema.sql).
--
-- Usuarios de prueba (todos con la contraseña  Prueba2026*):
--   admin@petcare.test   rol administrador
--   maria@petcare.test   rol usuario, con 2 mascotas
--   carlos@petcare.test  rol usuario, con 1 mascota
--   bloqueado@petcare.test  usuario deshabilitado (para probar el mensaje de cuenta deshabilitada)
-- Las fechas se calculan a partir de hoy, así el panel siempre muestra recordatorios.
-- Las contraseñas están guardadas como hash PBKDF2, nunca en texto plano.
-- ============================================================================

USE petcare_digital;

INSERT INTO auth_user (id, password, last_login, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined) VALUES
(1, 'pbkdf2_sha256$1000000$petcaresalt0001$kPiJNf1Zfn/1MSC7Lq7uhCZQOC9LGR/xXuZ5B7k8Xek=', NULL, 1, 'admin@petcare.test',     'Administrador', '', 'admin@petcare.test',     1, 1, NOW()),
(2, 'pbkdf2_sha256$1000000$petcaresalt0001$kPiJNf1Zfn/1MSC7Lq7uhCZQOC9LGR/xXuZ5B7k8Xek=', NULL, 0, 'maria@petcare.test',     'María',         '', 'maria@petcare.test',     0, 1, NOW()),
(3, 'pbkdf2_sha256$1000000$petcaresalt0001$kPiJNf1Zfn/1MSC7Lq7uhCZQOC9LGR/xXuZ5B7k8Xek=', NULL, 0, 'carlos@petcare.test',    'Carlos',        '', 'carlos@petcare.test',    0, 1, NOW()),
(4, 'pbkdf2_sha256$1000000$petcaresalt0001$kPiJNf1Zfn/1MSC7Lq7uhCZQOC9LGR/xXuZ5B7k8Xek=', NULL, 0, 'bloqueado@petcare.test', 'Usuario',       'Bloqueado', 'bloqueado@petcare.test', 0, 0, NOW());

INSERT INTO mascotas (id_mascota, id_usuario, nombre, especie, raza, sexo, fecha_nacimiento) VALUES
(1, 2, 'Luna',  'perro', 'Criollo',   'hembra', '2019-03-12'),
(2, 2, 'Michi', 'gato',  'Siamés',    'macho',  '2021-07-01'),
(3, 3, 'Toby',  'perro', 'Schnauzer', 'macho',  '2018-11-20');

INSERT INTO vacunas (id_vacuna, id_mascota, nombre, fecha_aplicacion, fecha_proxima, observaciones) VALUES
(1, 1, 'Rabia',      CURDATE() - INTERVAL 350 DAY, CURDATE() + INTERVAL 15 DAY, 'Sin reacción'),
(2, 1, 'Parvovirus', CURDATE() - INTERVAL 400 DAY, CURDATE() - INTERVAL 35 DAY, 'Refuerzo pendiente'),
(3, 2, 'Triple felina', CURDATE() - INTERVAL 100 DAY, CURDATE() + INTERVAL 265 DAY, ''),
(4, 3, 'Rabia',      CURDATE() - INTERVAL 30 DAY,  CURDATE() + INTERVAL 335 DAY, 'Aplicada en la clínica del barrio');

INSERT INTO desparasitaciones (id_desparasitacion, id_mascota, tipo, producto, fecha_aplicacion, fecha_proxima) VALUES
(1, 1, 'interna', 'Drontal',    CURDATE() - INTERVAL 80 DAY, CURDATE() + INTERVAL 10 DAY),
(2, 2, 'externa', 'Frontline',  CURDATE() - INTERVAL 20 DAY, CURDATE() + INTERVAL 10 DAY),
(3, 3, 'interna', 'Drontal',    CURDATE() - INTERVAL 15 DAY, CURDATE() + INTERVAL 75 DAY);

INSERT INTO citas (id_cita, id_mascota, motivo, lugar, fecha_hora, estado) VALUES
(1, 1, 'Control general',     'Clínica Veterinaria Sur', NOW() + INTERVAL 3 DAY,  'programada'),
(2, 2, 'Aplicar vacuna',      'Clínica Veterinaria Sur', NOW() - INTERVAL 2 DAY,  'programada'),
(3, 3, 'Limpieza dental',     'Veterinaria Tunjuelito',  NOW() - INTERVAL 40 DAY, 'realizada'),
(4, 1, 'Revisión de la piel', 'Veterinaria Tunjuelito',  NOW() - INTERVAL 10 DAY, 'cancelada');

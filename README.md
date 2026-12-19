# PetCare Digital

Aplicación web para llevar el control de la salud de perros y gatos: carné de vacunas, desparasitaciones y citas con el veterinario. Está pensada para adultos mayores del sur de Bogotá, por eso usa letra grande y mensajes cortos.

Proyecto de formación del programa Técnico en Programación de Software, SENA Regional Cauca (ficha 30336034).

**Autora:** Diana María Mancera Reinosa

## Estado

Segunda entrega del PMV (diciembre de 2026). Ya funciona:

- Registro, inicio de sesión y cierre de sesión, con contraseñas guardadas con hash (PBKDF2 de Django).
- Dos roles: usuario y administrador. Las rutas están protegidas y un usuario no puede ver las mascotas de otro.
- Mascotas: crear, listar, editar y eliminar, con carné digital.
- Vacunas y desparasitaciones: crear, editar y eliminar.
- Citas: programar, editar, cancelar y marcar como realizada. Al marcarla se puede registrar la vacuna aplicada en la misma operación (transacción).
- Panel de inicio con lo que vence en los próximos 30 días y lo que ya venció.
- Administración de usuarios: el administrador puede habilitar o deshabilitar cuentas.
- 25 pruebas automáticas.

## Tecnologías

| Parte | Herramienta |
|---|---|
| Lenguaje y framework | Python 3.10 o superior y Django 5.2 |
| Base de datos | MySQL 8 |
| Interfaz | HTML5, CSS3 y Bootstrap 5 |
| Control de versiones | Git y GitHub |
| Diseño | Figma |
| Gestión | Jira |

## Estructura

```
petcare/        configuración del proyecto (settings, urls)
cuentas/        registro, login y roles
mascotas/       mascotas, vacunas, desparasitaciones, citas, panel y administración
templates/      pantallas HTML
database/       esquema.sql y datos_prueba.sql
```

## Cómo ejecutarlo en Windows

1. Instale Python 3.10 o superior desde python.org y marque «Add Python to PATH». Compruebe con `python --version`.
2. Abra una terminal dentro de la carpeta del proyecto y cree el entorno virtual:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. En MySQL Workbench cree la base vacía:

   ```sql
   CREATE DATABASE petcare_digital CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

4. Copie `.env.example` con el nombre `.env` y escriba allí la contraseña de su MySQL y una SECRET_KEY propia.
5. Cree las tablas y cargue los datos de prueba:

   ```
   python manage.py migrate
   ```

   Luego ejecute `database/datos_prueba.sql` en Workbench (File > Open SQL Script, y el rayo para correrlo).
6. Arranque el servidor y abra http://127.0.0.1:8000

   ```
   python manage.py runserver
   ```

### Usuarios de prueba

Todos usan la contraseña `Prueba2026*` (solo sirven con los datos de prueba).

| Correo | Rol |
|---|---|
| admin@petcare.test | Administrador |
| maria@petcare.test | Usuario, con 2 mascotas |
| carlos@petcare.test | Usuario, con 1 mascota |
| bloqueado@petcare.test | Cuenta deshabilitada |

## Pruebas

```
python manage.py test
```

Para correrlas sin MySQL, con una base temporal de SQLite: en `.env` ponga `DB_ENGINE=sqlite`.

## Base de datos

`python manage.py migrate` crea las tablas. `database/esquema.sql` trae el mismo diseño en SQL para consultarlo o usarlo directamente (instrucciones al inicio del archivo). `database/petcare_digital_esquema.sql` es el primer borrador del modelo, que se conserva como historial.

## Variables de entorno

Están descritas en `.env.example`. El archivo `.env` real nunca se sube al repositorio.

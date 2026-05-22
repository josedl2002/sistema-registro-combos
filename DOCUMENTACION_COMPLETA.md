# Sistema de Retiro de Combos - Documentación Completa

## Índice

1. [Descripción del Sistema](#descripción-del-sistema)
2. [Arquitectura y Modelos de Datos](#arquitectura-y-modelos-de-datos)
3. [Lógica de Negocio](#lógica-de-negocio)
4. [Estructura del Proyecto](#estructura-del-proyecto)
5. [Requisitos e Instalación Local](#requisitos-e-instalación-local)
6. [Configuración de Base de Datos](#configuración-de-base-de-datos)
7. [Instalación en Servidor](#instalación-en-servidor)
8. [Configuración de Producción](#configuración-de-producción)
9. [Mantenimiento y Operaciones](#mantenimiento-y-operaciones)
10. [Solución de Problemas Comunes](#solución-de-problemas-comunes)

---

## 1. Descripción del Sistema

El **Sistema de Retiro de Combos** es una aplicación web desarrollada en Django que permite gestionar el retiro de combos por parte de los trabajadores de una organización. El sistema se integra con una base de datos externa (mppt_2026) para obtener los datos de los trabajadores y mantener un registro auditoría de todos los retiros realizados.

### Características Principales

- **Búsqueda por cédula**: Integración con BD externa MPPT para obtener datos del trabajador
- **Gestión de combos**: Solo un combo puede estar activo a la vez en todo el sistema
- **Registro de retiros**: Tabla pivote que relaciona trabajador + combo + fecha
- **Reportes exportables**: Exportación a Excel con filtros avanzados
- **API REST**: Endpoints AJAX para búsqueda asíncrona

---

## 2. Arquitectura y Modelos de Datos

### 2.1 Modelo: Trabajador

```python
class Trabajador(models.Model):
    cedula = CharField(unique=True, db_index=True)  # PK natural
    nombre = CharField(max_length=100)
    apellido = CharField(max_length=100)
    telefono = CharField(max_length=20, blank=True)
    email = EmailField(blank=True)
    unidad_adscripcion = CharField(max_length=200, blank=True)
    cargo = CharField(max_length=200, blank=True)
    fuente = CharField(choices=[('mppt_db', 'Base de datos MPPT'), ('manual', 'Registro manual')])
    fecha_creacion = DateTimeField(auto_now_add=True)
    fecha_actualizacion = DateTimeField(auto_now=True)
```

**Características**:
- Se sincroniza automáticamente desde la BD externa mppt_2026
- Solo se actualiza si hay cambios en los datos fuente
- Mantiene historial de fuente de origen

### 2.2 Modelo: Combo

```python
class Combo(models.Model):
    nombre = CharField(unique=True, max_length=100)
    descripcion = TextField(blank=True)
    activo = BooleanField(default=True, db_index=True)
    fecha_creacion = DateTimeField(auto_now_add=True)
    fecha_actualizacion = DateTimeField(auto_now=True)
```

**Características**:
- **REGLA CRÍTICA**: Solo 1 combo puede estar activo a la vez
- Al activar uno, se desactivan automáticamente los demás
- No se puede eliminar si tiene retiros asociados

### 2.3 Modelo: RegistroRetiro (Tabla Pivote)

```python
class RegistroRetiro(models.Model):
    trabajador = ForeignKey(Trabajador, related_name='registros_retiro')
    combo = ForeignKey(Combo, related_name='registros')
    fecha_retiro = DateTimeField(default=timezone.now, db_index=True)
    observaciones = TextField(blank=True)
    operador = CharField(max_length=100, blank=True)

    class Meta:
        constraints = [
            UniqueConstraint(
                fields=['trabajador', 'combo'],
                name='unico_retiro_por_trabajador_combo'
            ),
        ]
```

**Características**:
- **Constraint único**: Un trabajador NO puede retirar el MISMO combo dos veces
- Permite retirar COMBOS DIFERENTES a lo largo del tiempo
- Registra: quién, qué combo, cuándo, quién registró

---

## 3. Lógica de Negocio

### 3.1 Reglas de Retiro

| Escenario |结果 |
|----------|------|
| Trabajador nuevo + Combo activo | ✅ Puede retirar |
| Ya retiró combo "A" + Combo activo es "B" | ✅ Puede retirar "B" |
| Ya retiró combo "A" + Combo activo es "A" | ❌ No puede retirar (ya tiene ese combo) |
| Ya retiró combo "A" + Combo activo es "B" + intenta retirar "A" | ❌ Constraint viola |

### 3.2 Flujo de Retiro

```
1. Operador ingresa cédula en dashboard
2. Sistema busca en BD externa MPPT (por cédula)
3. Si encuentra:
   a. Sincroniza/actualiza datos del trabajador
   b. Verifica si ya retiró el combo ACTUAL
   c. Si NO → muestra botón "Marcar Retiro"
   d. Si SÍ → muestra alerta "Ya retiró este combo"
4. Operador confirma retiro
5. Sistema crea RegistroRetiro
6. Redirect a dashboard con mensaje éxito
```

### 3.3 Cambio de Combo Activo

Cuando se cambia el combo activo:
1. El anterior combo se desactiva automáticamente
2. Los trabajadores que habían retirado el combo anterior pueden теперь retirar el nuevo
3. Se guarda historial de todos los retiros

---

## 4. Estructura del Proyecto

```
combo-retiro-system/
├── apps/
│   └── combos/
│       ├── __init__.py
│       ├── admin.py          # Configuración Django Admin
│       ├── apps.py           # Configuración de app
│       ├── context_processors.py
│       ├── forms.py         # Formularios Django
│       ├── models.py        # Modelos de base de datos
│       ├── services.py       # Lógica de negocio (BD externa, Excel)
│       ├── urls.py          # Rutas de URL
│       ├── views.py         # Vistas principal
│       ├── migrations/      # Migraciones Django
│       └── templates/
│           └── combos/
│               ├── base.html
│               ├── dashboard.html
│               ├── reportes.html
│               └── ...
├── config/
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py         # Configuración base
│   │   ├── local.py       # Desarrollo
│   │   └── production.py # Producción
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── generar_documento.py    # Script auxiliar
├── requirements.txt       # Dependencias Python
├── README.md
└── venv/                 # Entorno virtual (no incluir en git)
```

---

## 5. Requisitos e Instalación Local

### 5.1 Requisitos del Sistema

```
- Python 3.10+ (recomendado 3.12)
- PostgreSQL 14+ (para base de datos local)
- PostgreSQL (para conexión a BD externa mppt_2026)
- Git (para control de versiones)
```

### 5.2 Crear Entorno Virtual

```bash
# 1. Crear directorio del proyecto
mkdir combo-retiro-system
cd combo-retiro-system

# 2. Crear entorno virtual
python3 -m venv venv

# 3. Activar entorno virtual
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 4. Actualizar pip
pip install --upgrade pip
```

### 5.3 Instalar Dependencias

```bash
# Instalar todas las dependencias
pip install -r requirements.txt

# Si no existe requirements.txt, instalar manualmente:
pip install django psycopg2-binary openpyxl python-dotenv
```

### 5.4 Configuración de Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```bash
# .env - Desarrollo local

# Configuración Django
DJANGO_SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de datos local (PostgreSQL)
DB_NAME=combo_retiro
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Base de datos externa MPPT (solo lectura)
MPPT_DB_NAME=mppt_2026
MPPT_DB_USER=postgres
MPPT_DB_PASSWORD=your-mppt-password
MPPT_DB_HOST=10.x.x.x  # IP del servidor MPPT
MPPT_DB_PORT=5432
```

### 5.5 Configuración de Base de Datos Local

```bash
# 1. Crear base de datos en PostgreSQL
createdb combo_retiro -U postgres

# 2. Ejecutar migraciones
python manage.py migrate

# 3. Crear superusuario (opcional)
python manage.py createsuperuser

# 4. Iniciar servidor de desarrollo
python manage.py runserver
```

### 5.6 Primer Uso

```bash
# 1. Acceder al admin Django
# http://localhost:8000/admin

# 2. Crear combos iniciales
# Ir a Combos > Agregar Combo
# Crear al menos un combo con activo=True

# 3. Probar en dashboard
# http://localhost:8000/
```

---

## 6. Configuración de Base de Datos

### 6.1 Estructura de Conexiones

El sistema usa **dos** conexiones a PostgreSQL:

| Conexión | Propósito | Permisos |
|----------|-----------|----------|
| DB local (settings.DATABASE) | Almacenar retiros, trabajadores sincronizados | Read/Write |
| MPPT_DB (settings.MPPT_DB_CONFIG) | Consultar datos de trabajadores | Read-Only |

### 6.2 Configuración en settings/base.py

```python
# Base de datos local
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DB_NAME'),
        'USER': env('DB_USER'),
        'PASSWORD': env('DB_PASSWORD'),
        'HOST': env('DB_HOST'),
        'PORT': env('DB_PORT'),
    }
}

# Base de datos externa MPPT (solo lectura)
MPPT_DB_CONFIG = {
    'dbname': env('MPPT_DB_NAME'),
    'user': env('MPPT_DB_USER'),
    'password': env('MPPT_DB_PASSWORD'),
    'host': env('MPPT_DB_HOST'),
    'port': env('MPPT_DB_PORT'),
}
```

---

## 7. Instalación en Servidor

### 7.1 Opciones de Servidor

| Opción | Difficulty | Notes |
|--------|------------|-------|
| PythonAnywhere | ⭐ Fácil | Gratis,_limitado |
| Railway | ⭐⭐ | Docker, gratis |
| DigitalOcean/AWS | ⭐⭐⭐ | Completo, costo |

### 7.2 Preparación del Servidor (Ubuntu/DEBIAN)

```bash
# 1. Actualizar sistema
sudo apt update && sudo apt upgrade -y

# 2. Instalar Python y dependencias
sudo apt install python3.12 python3.12-venv python3-pip git postgresql postgresql-contrib libpq-dev -y

# 3. Instalar Nginx (para producción)
sudo apt install nginx -y
```

### 7.3 Configuración de PostgreSQL en Servidor

```bash
# 1. Iniciar PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 2. Crear usuario y base de datos
sudo -u postgres createuser -P combo_user
sudo -u postgres createdb combo_retiro -O combo_user

# 3. Configurar pg_hba.conf para permitir conexiones
# Editar: /etc/postgresql/16/main/pg_hba.conf
# Agregar:
# host    combo_retiro    combo_user    127.0.0.1/32    md5
```

### 7.4 Despliegue con Gunicorn + Nginx

```bash
# 1. Crear directorio de la aplicación
sudo mkdir -p /var/www/combo-retiro-system
cd /var/www/combo-retiro-system

# 2. Clonar o copiar el proyecto
sudo git clone <repo-url> .
# O copiar archivos directamente

# 3. Crear entorno virtual
sudo python3 -m venv venv
sudo source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Configurar variables de entorno
sudo nano .env
# (Agregar configuración de producción)

# 6. Ejecutar migraciones
python manage.py migrate

# 7. Recolectar archivos estáticos
python manage.py collectstatic
```

### 7.5 Configurar Gunicorn como Servicio Systemd

```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/combo-retiro.service
```

```ini
[Unit]
Description=Gunicorn instance for Combo Retiro System
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/combo-retiro-system
Environment="PATH=/var/www/combo-retiro-system/venv/bin"
Environment="DJANGO_SETTINGS_MODULE=config.settings.production"
ExecStart=/var/www/combo-retiro-system/venv/bin/gunicorn --workers 3 --bind unix:/var/www/combo-retiro-system/combo_retiro.sock config.wsgi:application
ExecReload=/bin/kill --signal HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
# Habilitar y iniciar servicio
sudo systemctl daemon-reload
sudo systemctl enable combo-retiro
sudo systemctl start combo-retiro
```

### 7.6 Configurar Nginx como Proxy Inverso

```bash
# Crear configuración del sitio
sudo nano /etc/nginx/sites-available/combo-retiro
```

```nginx
server {
    listen 80;
    server_name tu-dominio.com www.tu-dominio.com;

    client_max_body_size 10M;

    location /static/ {
        alias /var/www/combo-retiro-system/staticfiles/;
    }

    location /media/ {
        alias /var/www/combo-retiro-system/media/;
    }

    location / {
        proxy_pass http://unix:/var/www/combo-retiro-system/combo_retiro.sock;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

```bash
# Habilitar sitio
sudo ln -s /etc/nginx/sites-available/combo-retiro /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 7.7 Configurar Firewall

```bash
# Habilitar firewall
sudo ufw enable

# Permitir servicios necesarios
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw allow 22/tcp   # SSH
```

### 7.8 Configurar SSL con Let's Encrypt (Opcional)

```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtener certificado
sudo certbot --nginx -d tu-dominio.com -d www.tu-dominio.com

# Auto-renovación
sudo certbot renew --dry-run
```

---

## 8. Configuración de Producción

### 8.1 settings/production.py

```python
from .base import *

DEBUG = False

ALLOWED_HOSTS = ['tu-dominio.com', 'www.tu-dominio.com', 'IP-del-servidor']

# Security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# HSTS
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### 8.2 Variables de Producción (.env)

```bash
# Producción
DJANGO_SECRET_KEY=<generar-key-larga-compleja>
DEBUG=False
ALLOWED_HOSTS=tudominio.com

# Base de datos local
DB_NAME=combo_retiro
DB_USER=combo_user
DB_PASSWORD=<password-fuerte>
DB_HOST=localhost
DB_PORT=5432

# MPPT (solo lectura)
MPPT_DB_NAME=mppt_2026
MPPT_DB_USER=combo_readonly
MPPT_DB_PASSWORD=<password-mppt>
MPPT_DB_HOST=10.x.x.x
MPPT_DB_PORT=5432
```

---

## 9. Mantenimiento y Operaciones

### 9.1 Comandos Útiles

```bash
# Aplicar migraciones pendientes
python manage.py migrate

# Crear migraciones (después de cambios en models.py)
python manage.py makemigrations

# Recolectar estáticos
python manage.py collectstatic

# Reiniciar Gunicorn
sudo systemctl restart combo-retiro

# Ver logs
sudo journalctl -u combo-retiro -f
sudo tail -f /var/log/nginx/access.log
```

### 9.2 Respaldo de Base de Datos

```bash
# Respaldo completo
pg_dump combo_retiro > backup_$(date +%Y%m%d).sql

# Restaurar
psql combo_retiro < backup_20240101.sql
```

### 9.3 Monitoreo

```bash
# Ver estado de servicios
sudo systemctl status postgresql
sudo systemctl status combo-retiro
sudo systemctl status nginx

# Ver uso de recursos
htop
df -h
```

---

## 10. Solución de Problemas Comunes

### 10.1 Error de Conexión a MPPT

```
psycopg2.OperationalError: could not connect to server
```

**Solución**:
1. Verificar que el servidor MPPT esté accesible
2. Verificar credentials en .env
3. Probar conexión: `psql -h IP_MPPT -U usuario -d mppt_2026`

### 10.2 Error de Migración

```
django.db.utils.OperationalError: relation "combos_combo" does not exist
```

**Solución**: Ejecutar migraciones
```bash
python manage.py migrate
```

### 10.3 Permisos en Archivos Estáticos

```
404 en staticfiles en producción
```

**Solución**:
```bash
python manage.py collectstatic
sudo chown -R www-data:www-data /var/www/combo-retiro-system/
```

### 10.4 Error de Gunicorn

```
ModuleNotFoundError: No module named 'django'
```

**Solución**: Verificar entorno virtual
```bash
source venv/bin/activate
which python
pip list | grep django
```

---

## Anexo: Estructura de la API

### Endpoints Disponibles

| URL | Método | Descripción |
|-----|--------|-------------|
| `/` | GET/POST | Dashboard principal |
| `/marcar/<cedula>/<combo_id>/` | POST | Registrar retiro |
| `/reportes/` | GET | Ver reportes |
| `/reportes/exportar/` | GET | Exportar a Excel |
| `/buscar/` | GET | Buscar por cédula (AJAX) |
| `/admin/` | GET | Panel de administración |
| `/combos/` | GET | Lista de combos |
| `/combos/nuevo/` | GET/POST | Crear combo |
| `/combos/editar/<pk>/` | GET/POST | Editar combo |
| `/combos/eliminar/<pk>/` | GET/POST | Eliminar combo |

---

## Licencia

MIT License - 2026

## Soporte

Para problemas o preguntas, crear un issue en el repositorio o contactar al equipo de desarrollo.
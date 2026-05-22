# Sistema de Retiro de Combos

Sistema Django para gestionar el retiro de combos con búsqueda por cédula, marcado de retiro, estadísticas con gráficos y exportación a Excel.

## Características

- Búsqueda rápida por cédula
- Visualización de datos del trabajador
- Botón para marcar retiro
- Registro de fecha y hora
- Panel de reportes con filtros
- Gráficos de estadísticas (Plotly)
- Exportación a Excel
- Interfaz moderna y responsive

## Requisitos

- Python 3.10+ (recomendado 3.12)
- PostgreSQL 14+

## Instalación

### 1. Clonar o copiar el proyecto

```bash
cd /home/usuario/Escritorio/Proyectos/combo-retiro-system
```

### 2. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar base de datos

Editar `config/settings/local.py` con las credenciales de PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'combo_retiro_db',
        'USER': 'postgres',
        'PASSWORD': 'tu_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5. Ejecutar migraciones

```bash
python manage.py migrate
```

### 6. Crear superusuario (opcional)

```bash
python manage.py createsuperuser
```

### 7. Ejecutar servidor

```bash
python manage.py runserver
```

## Uso

1. Accede a `http://localhost:8000`
2. Busca por cédula para ver registros
3. Crea nuevos registros con el formulario
4. Marca retiros con el botón verde
5. Ve a Reportes para ver estadísticas y exportar
6. Accede a `/combos/estadisticas/` para ver gráficos

## Rutas

| URL | Descripción |
|-----|-------------|
| `/` | Dashboard principal |
| `/reportes/` | Reportes y filtros |
| `/combos/` | Lista de combos |
| `/combos/estadisticas/` | Gráficos de estadísticas |
| `/admin/` | Panel de administración |

## Estructura

```
combo-retiro-system/
├── apps/combos/
│   ├── models.py          # Modelos de datos
│   ├── views.py           # Vistas
│   ├── forms.py           # Formularios
│   ├── services.py        # Lógica de negocio
│   └── templates/combos/  # Templates HTML
├── config/settings/       # Configuración Django
├── dashboard_estadisticas.py  # Dashboard Streamlit (legacy)
├── requirements.txt      # Dependencias
└── manage.py
```

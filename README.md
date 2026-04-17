# Sistema de Registro de Combos

Sistema Django para gestionar el retiro de combos con búsqueda por cédula, marcado de retiro y exportación a Excel.

## Características

- ✅ Búsqueda rápida por cédula
- ✅ Visualización de datos de la persona
- ✅ Botón para marcar retiro
- ✅ Registro de fecha y hora
- ✅ Panel de reportes con filtros
- ✅ Exportación a Excel
- ✅ Interfaz moderna y responsive

## Instalación

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o: venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar migraciones
python manage.py makemigrations
python manage.py migrate

# Crear superusuario (opcional)
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver
```

## Uso

1. Accede a `http://localhost:8000`
2. Busca por cédula para ver registros
3. Crea nuevos registros con el formulario
4. Marca retiros con el botón verde
5. Ve a Reportes para ver estadísticas y exportar

## Estructura

```
combo-retiro-system/
├── apps/combos/
│   ├── models.py          # Modelos de datos
│   ├── views.py           # Vistas
│   ├── forms.py           # Formularios
│   ├── services.py        # Lógica de negocio (Excel)
│   └── templates/combos/  # Templates HTML
├── config/settings/       # Configuración Django
└── manage.py
```

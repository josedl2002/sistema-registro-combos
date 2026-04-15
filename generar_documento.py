"""
Script para generar documento Word detallado del proyecto Combo Retiro System.
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

doc = Document()

# ============================================================
# ESTILOS
# ============================================================
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)
font.color.rgb = RGBColor(0x33, 0x33, 0x33)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.space_before = Pt(3)

# Heading 1
h1 = doc.styles['Heading 1']
h1.font.size = Pt(22)
h1.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)
h1.font.bold = True
h1.paragraph_format.space_before = Pt(24)
h1.paragraph_format.space_after = Pt(12)

# Heading 2
h2 = doc.styles['Heading 2']
h2.font.size = Pt(16)
h2.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
h2.font.bold = True
h2.paragraph_format.space_before = Pt(18)
h2.paragraph_format.space_after = Pt(8)

# Heading 3
h3 = doc.styles['Heading 3']
h3.font.size = Pt(13)
h3.font.color.rgb = RGBColor(0x43, 0x38, 0xCA)
h3.font.bold = True
h3.paragraph_format.space_before = Pt(12)
h3.paragraph_format.space_after = Pt(6)

def add_horizontal_line(doc):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '2563EB')
    pBdr.append(bottom)
    pPr.append(pBdr)

def add_code_block(doc, code_text, language='python'):
    p = doc.add_paragraph()
    run = p.add_run(f'{language}\n{code_text}')
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x1E, 0x1E, 0x1E)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

def add_table_with_style(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(10)
    
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_text in enumerate(row_data):
            cell = table.rows[row_idx + 1].cells[col_idx]
            cell.text = str(cell_text)
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(10)
    
    return table

# ============================================================
# PÁGINA DE PORTADA
# ============================================================
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('SISTEMA DE RETIRO DE COMBOS')
run.font.size = Pt(32)
run.font.bold = True
run.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Documentación Técnica Completa')
run.font.size = Pt(20)
run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

doc.add_paragraph()
add_horizontal_line(doc)
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Desarrollado con Django 5.0')
run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run(f'Fecha de generación: {datetime.datetime.now().strftime("%d de abril de 2026")}')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Ubicación: /home/usuario/Escritorio/Proyectos/combo-retiro-system')
run.font.size = Pt(11)
run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

doc.add_page_break()

# ============================================================
# TABLA DE CONTENIDO
# ============================================================
doc.add_heading('Tabla de Contenido', level=1)
add_horizontal_line(doc)

contenido = [
    ('1.', 'Introducción y Contexto del Proyecto'),
    ('2.', 'Arquitectura y Estructura del Proyecto'),
    ('3.', 'Configuración Inicial de Django'),
    ('4.', 'Modelo de Datos: Diseño de la Base de Datos'),
    ('5.', 'Integración con API Externa (carnet.mppt.gob.ve)'),
    ('6.', 'Vistas (Views): Lógica de Negocio'),
    ('7.', 'Templates: Interfaz de Usuario'),
    ('8.', 'Sistema de URLs y Enrutamiento'),
    ('9.', 'Exportación a Excel con openpyxl'),
    ('10.', 'Panel de Administración Django'),
    ('11.', 'Problemas Encontrados y Soluciones Aplicadas'),
    ('12.', 'Flujo Completo de la Aplicación'),
    ('13.', 'Dependencias y Requisitos'),
    ('14.', 'Cómo Ejecutar el Proyecto'),
    ('15.', 'Conclusiones y Lecciones Aprendidas'),
]

for num, titulo in contenido:
    p = doc.add_paragraph()
    run = p.add_run(f'{num} {titulo}')
    run.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(4)

doc.add_page_break()

# ============================================================
# CAPÍTULO 1: INTRODUCCIÓN
# ============================================================
doc.add_heading('1. Introducción y Contexto del Proyecto', level=1)
add_horizontal_line(doc)

doc.add_heading('1.1 Objetivo del Proyecto', level=2)
doc.add_paragraph(
    'Se desarrolló un sistema web para gestionar el retiro de combos (paquetes/beneficios) '
    'por parte de personas registradas en una base de datos gubernamental. El sistema permite:'
)

bullets = [
    'Buscar personas por número de cédula en una API externa del gobierno (carnet.mppt.gob.ve)',
    'Visualizar los datos de la persona encontrada: cédula, nombre, apellido, unidad de adscripción y cargo',
    'Registrar con un botón que la persona retiró su combo, con fecha y hora exacta',
    'Generar reportes con filtros y exportarlos a Excel',
]
for b in bullets:
    doc.add_paragraph(b, style='List Bullet')

doc.add_heading('1.2 Requisitos del Cliente', level=2)
doc.add_paragraph(
    'El cliente solicitó específicamente que el sistema fuera simple: un buscador de cédula que '
    'trajera los datos de la API y mostrara un botón grande para confirmar el retiro del combo. '
    'No se requería un proceso de asignación de combos, solo el registro directo del retiro.'
)

doc.add_heading('1.3 Tecnologías Utilizadas', level=2)

add_table_with_style(doc, 
    ['Tecnología', 'Versión', 'Propósito'],
    [
        ['Python', '3.12', 'Lenguaje de programación'],
        ['Django', '5.0.14', 'Framework web principal'],
        ['PostgreSQL', '16.9', 'Base de datos principal'],
        ['psycopg2-binary', '2.9.11', 'Driver PostgreSQL para Python'],
        ['openpyxl', '3.1.5', 'Generación de archivos Excel'],
        ['requests', '2.33.1', 'Consumo de API externa'],
        ['Bootstrap 5.3', 'CDN', 'Framework CSS para interfaz'],
    ]
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 2: ARQUITECTURA
# ============================================================
doc.add_heading('2. Arquitectura y Estructura del Proyecto', level=1)
add_horizontal_line(doc)

doc.add_heading('2.1 Patrón MVT de Django', level=2)
doc.add_paragraph(
    'Django utiliza el patrón Model-View-Template (MVT), una variante del MVC tradicional:'
)

add_table_with_style(doc,
    ['Capa', 'Archivo', 'Responsabilidad'],
    [
        ['Model', 'models.py', 'Definición de tablas y relaciones en la BD'],
        ['View', 'views.py', 'Lógica de negocio, consultas API, respuestas HTTP'],
        ['Template', '*.html', 'Presentación visual e interfaz de usuario'],
    ]
)

doc.add_heading('2.2 Estructura de Directorios', level=2)
add_code_block(doc, '''combo-retiro-system/
├── config/                          # Configuración principal del proyecto
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py                 # Configuración base compartida
│   │   ├── local.py                # Configuración de desarrollo
│   │   └── production.py           # Configuración de producción
│   ├── urls.py                     # URLs principales del proyecto
│   └── wsgi.py                     # Configuración WSGI para despliegue
├── apps/
│   ├── __init__.py
│   └── combos/                     # Aplicación principal
│       ├── __init__.py
│       ├── apps.py                 # Configuración de la app
│       ├── models.py               # Modelos: Combo, RegistroRetiro
│       ├── views.py                # Vistas: Dashboard, API, Reportes
│       ├── forms.py                # Formularios Django
│       ├── services.py             # Lógica de negocio: API client + Excel
│       ├── admin.py                # Configuración del admin Django
│       ├── urls.py                 # URLs de la app combos
│       ├── migrations/             # Migraciones de base de datos
│       └── templates/combos/       # Templates HTML
│           ├── base.html           # Template base con estilos
│           ├── dashboard.html      # Página principal
│           ├── reportes.html       # Página de reportes
│           └── crear_registro.html # Formulario de creación
├── static/                         # Archivos estáticos (CSS, JS)
├── media/                          # Archivos subidos por usuarios
├── manage.py                       # Script de gestión de Django
├── requirements.txt                # Dependencias del proyecto
├── venv/                           # Entorno virtual de Python
├── db.sqlite3                      # Base de datos SQLite
└── README.md                       # Documentación rápida''', 'text')

doc.add_heading('2.3 Configuración Modular de Settings', level=2)
doc.add_paragraph(
    'Se implementó una configuración modular con tres archivos: base.py contiene la configuración '
    'compartida, local.py hereda de base.py con DEBUG=True para desarrollo, y production.py hereda '
    'con DEBUG=False para producción. Esto permite cambiar entre entornos fácilmente.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 3: CONFIGURACIÓN INICIAL
# ============================================================
doc.add_heading('3. Configuración Inicial de Django', level=1)
add_horizontal_line(doc)

doc.add_heading('3.1 Instalación y Configuración', level=2)
doc.add_paragraph(
    'El primer paso fue crear la estructura del proyecto manualmente (sin usar "django-admin startproject") '
    'para tener control total sobre la organización. Se configuró Django 5.0.14 con las siguientes decisiones:'
)

doc.add_paragraph('Settings base.py - Configuración clave:', style='List Number')
add_code_block(doc, '''# Aplicaciones instaladas de Django
DJANGO_APPS = [
    'django.contrib.admin',      # Panel de administración
    'django.contrib.auth',        # Sistema de autenticación
    'django.contrib.contenttypes', # Tipos de contenido
    'django.contrib.sessions',    # Sistema de sesiones
    'django.contrib.messages',    # Sistema de mensajes flash
    'django.contrib.staticfiles', # Archivos estáticos
]

# Aplicaciones propias
LOCAL_APPS = [
    'apps.combos',               # Nuestra app principal
]

# Configuración regional
LANGUAGE_CODE = 'es'
TIME_ZONE = 'America/Lima'

# Base de datos PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'combo_retiro_db',
        'USER': 'postgres',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# URL de la API externa
API_CARNET_BASE_URL = 'http://carnet.mppt.gob.ve/api_siges.php'

# Archivos estáticos
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']''')

doc.add_paragraph(
    'Se eligió PostgreSQL 16.9 como base de datos principal por ser un sistema robusto, escalable '
    'y adecuado para producción. Inicialmente se usó SQLite3 para desarrollo rápido, pero luego se '
    'migró a PostgreSQL para tener un entorno más cercano al de producción.'
)

doc.add_heading('3.3 Migración de SQLite3 a PostgreSQL', level=2)
doc.add_paragraph(
    'Proceso que se siguió para cambiar la base de datos:'
)
doc.add_paragraph('Se creó la base de datos en PostgreSQL: "CREATE DATABASE combo_retiro_db"', style='List Number')
doc.add_paragraph('Se instaló el driver psycopg2-binary: "pip install psycopg2-binary"', style='List Number')
doc.add_paragraph('Se actualizó el settings/base.py cambiando el ENGINE de sqlite3 a postgresql', style='List Number')
doc.add_paragraph('Se ejecutó "python manage.py migrate" para crear todas las tablas en PostgreSQL', style='List Number')
doc.add_paragraph('Se verificó que las 12 tablas se crearon correctamente', style='List Number')

doc.add_heading('3.4 Problema: Conflicto con Puerto 8000', level=2)
doc.add_paragraph(
    'Problema: El usuario ya tenía un servidor Laravel corriendo en el puerto 8000 (localhost:8000). '
    'Si Django usaba el mismo puerto, habría conflicto.'
)
doc.add_paragraph(
    'Solución: Se configuró Django para correr en el puerto 8001 usando el comando '
    '"python manage.py runserver 8001". Ambos servidores coexisten sin problemas.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 4: MODELOS
# ============================================================
doc.add_heading('4. Modelo de Datos: Diseño de la Base de Datos', level=1)
add_horizontal_line(doc)

doc.add_heading('4.1 Modelo Combo', level=2)
doc.add_paragraph(
    'Representa los diferentes tipos de combos disponibles. Es una tabla maestra simple:'
)
add_code_block(doc, '''class Combo(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        ordering = ['nombre']''')

doc.add_heading('4.2 Modelo RegistroRetiro', level=2)
doc.add_paragraph(
    'Este es el modelo central del sistema. Cada vez que una persona retira un combo, '
    'se crea un registro aquí:'
)
add_code_block(doc, '''class RegistroRetiro(models.Model):
    cedula = models.CharField(max_length=20, db_index=True)
    nombre_completo = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20, blank=True)
    unidad_adscripcion = models.CharField(max_length=200, blank=True)
    combo = models.ForeignKey(Combo, on_delete=models.PROTECT, null=True, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_retiro = models.DateTimeField(null=True, blank=True)
    retirado = models.BooleanField(default=False, db_index=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-fecha_registro']
        indexes = [
            models.Index(fields=['cedula']),
            models.Index(fields=['retirado']),
            models.Index(fields=['fecha_registro']),
        ]
    
    def marcar_retiro(self):
        """Marca el combo como retirado con timestamp actual."""
        self.retirado = True
        self.fecha_retiro = timezone.now()
        self.save(update_fields=['retirado', 'fecha_retiro'])''')

doc.add_heading('4.3 Decisiones de Diseño en los Modelos', level=2)

add_table_with_style(doc,
    ['Decisión', 'Razón', 'Beneficio'],
    [
        ['db_index=True en cedula', 'Se busca frecuentemente por cédula', 'Consultas más rápidas'],
        ['db_index=True en retirado', 'Se filtra por estado en reportes', 'Filtrado eficiente'],
        ['auto_now_add=True', 'Fecha automática al crear', 'Sin errores de fecha manual'],
        ['on_delete=models.PROTECT', 'Evita borrar combos con registros', 'Integridad referencial'],
        ['combo nullable', 'No siempre se asigna un combo específico', 'Flexibilidad'],
        ['método marcar_retiro()', 'Centraliza la lógica de retiro', 'DRY, sin duplicación'],
    ]
)

doc.add_heading('4.4 Problema: Agregar campo unidad_adscripcion', level=2)
doc.add_paragraph(
    'Problema: El modelo original no tenía el campo "unidad_adscripcion". Cuando se descubrió que '
    'la API proporcionaba este dato, fue necesario agregarlo.'
)
doc.add_paragraph(
    'Solución: Se añadió el campo al modelo y se ejecutó "python manage.py makemigrations" que '
    'generó automáticamente la migración 0003_registroretiro_unidad_adscripcion.py. Luego '
    '"python manage.py migrate" aplicó el cambio a la base de datos sin perder datos existentes.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 5: INTEGRACIÓN API
# ============================================================
doc.add_heading('5. Integración con API Externa (carnet.mppt.gob.ve)', level=1)
add_horizontal_line(doc)

doc.add_heading('5.1 Estructura de la API', level=2)
doc.add_paragraph(
    'La API del gobierno venezolano ubicada en http://carnet.mppt.gob.ve/api_siges.php es un '
    'endpoint REST que acepta solicitudes GET con el parámetro "cedula" y retorna datos de la persona:'
)
add_code_block(doc, '''URL: http://carnet.mppt.gob.ve/api_siges.php?cedula=29706687

Respuesta JSON:
{
  "status": "exito",
  "mensaje": "<HTML con datos formateados>",
  "datos": {
    "codemp": "0001",
    "codper": "0029706687",
    "nacper": "V",
    "cedper": "29706687",
    "nomper": "JOSE DANIEL",
    "apeper": "LARA YVIMAS",
    "unidad_adscripcion": "OFICINA DE TECNOLOGIA...",
    "descar": "CONT - PI",
    "telhabper": "04127101838",
    "telmovper": "04122020749",
    "coreleper": "LARAYVIMASJD@GMAIL,.COM",
    "nomina": "NOMINA CONTRATADOS",
    "sede": "SEDE PRINCIPAL",
    "estatus_nomina": "Activo",
    ...
  }
}''')

doc.add_heading('5.2 Cliente API - APICarnetClient', level=2)
doc.add_paragraph(
    'Se creó una clase dedicada en services.py para consumir la API de forma organizada y reutilizable:'
)
add_code_block(doc, '''class APICarnetClient:
    """Cliente para la API del carnet."""
    
    def __init__(self, base_url='http://carnet.mppt.gob.ve/api_siges.php'):
        self.base_url = base_url
        self.timeout = 10  # 10 segundos máximo
    
    def buscar_por_cedula(self, cedula: str) -> Optional[dict]:
        try:
            params = {'cedula': cedula.strip()}
            response = requests.get(
                self.base_url,
                params=params,
                timeout=self.timeout,
                headers={'Accept': 'application/json'}
            )
            response.raise_for_status()
            data = response.json()
            
            # Verificar que la respuesta sea exitosa
            if data.get('status') == 'exito' and 'datos' in data:
                return self._procesar_respuesta(data['datos'])
            return None
            
        except requests.exceptions.Timeout:
            logger.error('Timeout al buscar cédula')
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f'Error conectando con API: {e}')
            return None
    
    def _procesar_respuesta(self, data: dict) -> dict:
        """Mapea campos de la API a nuestro formato estándar."""
        nomper = data.get('nomper', '')
        apeper = data.get('apeper', '')
        return {
            'cedula': data.get('cedper', ''),
            'nombre': nomper,
            'apellido': apeper,
            'nombre_completo': f"{nomper} {apeper}".strip(),
            'unidad_adscripcion': data.get('unidad_adscripcion', ''),
            'telefono': data.get('telmovper') or data.get('telhabper', ''),
            'cargo': data.get('descar', ''),
            'sede': data.get('sede', ''),
            'email': data.get('coreleper', ''),
        }''')

doc.add_heading('5.3 Mapeo de Campos de la API', level=2)
add_table_with_style(doc,
    ['Campo API', 'Campo Interno', 'Descripción'],
    [
        ['cedper', 'cedula', 'Número de cédula de identidad'],
        ['nomper', 'nombre', 'Nombre(s) de la persona'],
        ['apeper', 'apellido', 'Apellido(s) de la persona'],
        ['unidad_adscripcion', 'unidad_adscripcion', 'Unidad donde trabaja'],
        ['descar', 'cargo', 'Cargo que desempeña'],
        ['telmovper', 'telefono', 'Teléfono móvil'],
        ['telhabper', 'telefono_habitacion', 'Teléfono de habitación'],
        ['coreleper', 'email', 'Correo electrónico'],
        ['sede', 'sede', 'Sede principal de trabajo'],
    ]
)

doc.add_heading('5.4 Manejo de Errores en la API', level=2)
doc.add_paragraph(
    'El cliente API maneja tres tipos de errores:'
)
doc.add_paragraph('Timeout (10 segundos): Si la API no responde, retorna None y loguea el error.', style='List Bullet')
doc.add_paragraph('Error de conexión: Si el servidor está caído, retorna None con mensaje de error.', style='List Bullet')
doc.add_paragraph('Error de parsing JSON: Si la respuesta no es JSON válido, retorna None.', style='List Bullet')

doc.add_page_break()

# ============================================================
# CAPÍTULO 6: VISTAS
# ============================================================
doc.add_heading('6. Vistas (Views): Lógica de Negocio', level=1)
add_horizontal_line(doc)

doc.add_heading('6.1 DashboardView - Vista Principal', level=2)
doc.add_paragraph(
    'Es la vista central del sistema. Maneja la búsqueda por cédula y muestra los resultados:'
)
add_code_block(doc, '''class DashboardView(View):
    """Búsqueda de persona por cédula."""
    template_name = 'combos/dashboard.html'
    
    def get(self, request):
        # Muestra el formulario vacío
        return render(request, self.template_name, {
            'cedula': '',
            'persona_data': None,
            'registro': None,
        })
    
    def post(self, request):
        cedula = request.POST.get('cedula', '').strip()
        
        if not cedula:
            messages.error(request, 'Ingrese una cédula para buscar')
            return render(request, self.template_name, {...})
        
        # 1. Buscar en la API externa
        persona_data = api_carnet_client.buscar_por_cedula(cedula)
        
        # 2. Verificar si ya tiene registro de retiro
        registro = None
        if persona_data:
            registro = RegistroRetiro.objects.filter(
                cedula__icontains=cedula
            ).select_related('combo').order_by('-fecha_registro').first()
        
        # 3. Mostrar resultados
        return render(request, self.template_name, {
            'cedula': cedula,
            'persona_data': persona_data,
            'registro': registro,
        })''')

doc.add_heading('6.2 MarcarRetiroView - Registrar Retiro', level=2)
doc.add_paragraph(
    'Esta vista crea el registro de retiro directamente cuando se presiona el botón verde. '
    'No requiere un proceso de asignación previo:'
)
add_code_block(doc, '''class MarcarRetiroView(View):
    """Crear registro y marcar retiro directamente."""
    
    def post(self, request, cedula, nombre, unidad, cargo):
        # Verificar si ya existe un registro
        registro = RegistroRetiro.objects.filter(
            cedula__iexact=cedula.strip()
        ).order_by('-fecha_registro').first()
        
        if registro and registro.retirado:
            messages.warning(request, 'Ya retiró su combo previamente.')
        else:
            if not registro:
                # Crear el registro directamente
                registro = RegistroRetiro.objects.create(
                    cedula=cedula.strip(),
                    nombre_completo=nombre,
                    unidad_adscripcion=unidad,
                )
            
            # Marcar como retirado
            registro.marcar_retiro()
            messages.success(request, f'✅ {nombre} - Combo retirado')
        
        return redirect('combos:dashboard')''')

doc.add_heading('6.3 BuscarCedulaAPIView - Endpoint JSON', level=2)
doc.add_paragraph(
    'Endpoint API interno que el frontend JavaScript usa para búsquedas asíncronas:'
)
add_code_block(doc, '''class BuscarCedulaAPIView(View):
    """API endpoint para búsqueda AJAX."""
    
    def get(self, request):
        cedula = request.GET.get('cedula', '').strip()
        
        if not cedula:
            return JsonResponse({'success': False, 'error': 'Cédula no proporcionada'})
        
        persona_data = api_carnet_client.buscar_por_cedula(cedula)
        
        if persona_data:
            return JsonResponse({'success': True, 'data': persona_data})
        
        return JsonResponse({
            'success': False,
            'error': 'Persona no encontrada en el sistema'
        }, status=404)''')

doc.add_heading('6.4 ReportesView - Listado con Filtros', level=2)
doc.add_paragraph(
    'Vista genérica basada en ListView que muestra todos los registros con capacidad de filtrado '
    'por cédula, estado (retirado/pendiente), combo y rango de fechas. Incluye estadísticas en tiempo real.'
)

doc.add_heading('6.5 ExportarExcelView - Descarga Excel', level=2)
doc.add_paragraph(
    'Aplica los mismos filtros que ReportesView y genera un archivo Excel descargable usando openpyxl, '
    'con formato profesional: encabezados azules, filas coloreadas por estado, filtros automáticos.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 7: TEMPLATES
# ============================================================
doc.add_heading('7. Templates: Interfaz de Usuario', level=1)
add_horizontal_line(doc)

doc.add_heading('7.1 Template Base (base.html)', level=2)
doc.add_paragraph(
    'Define la estructura visual común: navbar con gradiente, contenedor principal con sombra, '
    'sistema de mensajes flash, y estilos CSS personalizados usando Bootstrap 5.3 CDN:'
)
add_code_block(doc, '''<!DOCTYPE html>
<html lang="es">
<head>
    <link href="bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        /* Gradientes y estilos personalizados */
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .main-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        .btn-retiro {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%);
            padding: 18px 50px;
            font-size: 1.3rem;
        }
    </style>
</head>
<body>
    {% block content %}{% endblock %}
</body>
</html>''')

doc.add_heading('7.2 Dashboard (dashboard.html)', level=2)
doc.add_paragraph(
    'La plantilla principal tiene tres secciones:'
)
doc.add_paragraph('Buscador: Input grande centrado con botón de búsqueda', style='List Bullet')
doc.add_paragraph('Datos de la persona: 5 tarjetas mostrando cédula, nombre, apellido, unidad y cargo', style='List Bullet')
doc.add_paragraph('Botón de retiro: Botón verde grande "YA RETIRÓ SU COMBO" con confirmación', style='List Bullet')

doc.add_heading('7.3 Reportes (reportes.html)', level=2)
doc.add_paragraph(
    'Incluye tarjetas de estadísticas (total, retirados, pendientes), formulario de filtros '
    '(cédula, estado, combo, rango de fechas), tabla paginada con resultados y botón de exportación a Excel.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 8: URLs
# ============================================================
doc.add_heading('8. Sistema de URLs y Enrutamiento', level=1)
add_horizontal_line(doc)

doc.add_heading('8.1 URLs Principales (config/urls.py)', level=2)
add_code_block(doc, '''urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.combos.urls', namespace='combos')),
]''')

doc.add_heading('8.2 URLs de la App (apps/combos/urls.py)', level=2)
add_table_with_style(doc,
    ['URL', 'Vista', 'Método', 'Descripción'],
    [
        ['/', 'DashboardView', 'GET/POST', 'Página principal con buscador'],
        ['/retiro/<cedula>/<nombre>/<unidad>/<cargo>/', 'MarcarRetiroView', 'POST', 'Registrar retiro'],
        ['/reportes/', 'ReportesView', 'GET', 'Listado con filtros'],
        ['/exportar/', 'ExportarExcelView', 'GET', 'Descarga archivo Excel'],
        ['/api/buscar-cedula/', 'BuscarCedulaAPIView', 'GET', 'API JSON para frontend'],
    ]
)

doc.add_heading('8.3 Uso de Namespaces', level=2)
doc.add_paragraph(
    'Se configuró app_name = "combos" en urls.py para usar namespacing. Esto significa que en '
    'templates y vistas se referencia como "combos:dashboard" en lugar de solo "dashboard". '
    'Esto previene conflictos de nombres si se agregan más apps.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 9: EXCEL
# ============================================================
doc.add_heading('9. Exportación a Excel con openpyxl', level=1)
add_horizontal_line(doc)

doc.add_heading('9.1 Función exportar_a_excel()', level=2)
doc.add_paragraph(
    'La función en services.py genera un archivo Excel profesional con las siguientes características:'
)

doc.add_paragraph('Encabezado con título y fecha de generación', style='List Bullet')
doc.add_paragraph('Encabezados de columna con fondo azul y texto blanco en negrita', style='List Bullet')
doc.add_paragraph('Filas con bordes y alineación profesional', style='List Bullet')
doc.add_paragraph('Columna "Estado" con código de color: verde para "Retirado", amarillo para "Pendiente"', style='List Bullet')
doc.add_paragraph('Filtros automáticos en la fila de encabezado', style='List Bullet')
doc.add_paragraph('Congelación de paneles desde la fila 5', style='List Bullet')
doc.add_paragraph('Anchos de columna optimizados para cada tipo de dato', style='List Bullet')

add_code_block(doc, '''# Estructura del Excel generado:
A1: "Reporte de Retiro de Combos" (título grande, centrado)
A2: "Generado: 07/04/2026 15:30:00" (cursiva, gris)
A4-K4: Encabezados de columnas (fondo azul, texto blanco)
A5-Kn: Datos de los registros (con colores por estado)

Columnas: ID | Cédula | Nombre | Unidad | Teléfono | Combo | 
          Fecha Registro | Fecha Retiro | Estado | A Tiempo | Obs''')

doc.add_page_break()

# ============================================================
# CAPÍTULO 10: ADMIN
# ============================================================
doc.add_heading('10. Panel de Administración Django', level=1)
add_horizontal_line(doc)

doc.add_paragraph(
    'Django incluye un panel de administración automático. Se configuró para mostrar:'
)

add_table_with_style(doc,
    ['Modelo', 'Configuración Admin'],
    [
        ['Combo', 'list_display: nombre, descripcion\nsearch_fields: nombre'],
        ['RegistroRetiro', 'list_display: cedula, nombre, unidad, combo, fechas, retirado\n'
                           'list_filter: retirado, combo, fecha_registro\n'
                           'search_fields: cedula, nombre, unidad\n'
                           'date_hierarchy: fecha_registro\n'
                           'actions: marcar_como_retirado'],
    ]
)

doc.add_paragraph(
    'La acción personalizada "marcar_como_retirado" permite seleccionar múltiples registros en el admin '
    'y marcarlos todos como retirados con un solo clic.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 11: PROBLEMAS Y SOLUCIONES
# ============================================================
doc.add_heading('11. Problemas Encontrados y Soluciones Aplicadas', level=1)
add_horizontal_line(doc)

doc.add_heading('Problema 1: Conflicto de Puerto 8000', level=2)
doc.add_paragraph(
    'Descripción: El usuario tenía un servidor Laravel corriendo en localhost:8000. '
    'Django por defecto usa el mismo puerto, causando conflicto.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se inició Django en el puerto 8001: "python manage.py runserver 8001". '
          'Ambos servidores coexisten sin interferencia.')

doc.add_heading('Problema 2: API no devolvía datos - Estructura de respuesta incorrecta', level=2)
doc.add_paragraph(
    'Descripción: Inicialmente el código buscaba los datos en la raíz del JSON (data.get("nomper")). '
    'La API en realidad devuelve los datos dentro de una clave "datos": {"status": "exito", "datos": {...}}. '
    'Por eso nunca encontraba los campos.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se corrigió el método buscar_por_cedula() para primero verificar '
          'data.get("status") == "exito" y luego acceder a data["datos"] para extraer los campos. '
          'Se descubrió la estructura real probando con la cédula 29706687 que el usuario confirmó existía.')

doc.add_heading('Problema 3: Nombre de parámetro de la API', level=2)
doc.add_paragraph(
    'Descripción: Se probó inicialmente con diferentes nombres de parámetro (cedper, ci, cedula_id) '
    'pero la API rechazaba todos menos "cedula".'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se identificó mediante pruebas que el parámetro correcto es "cedula". '
          'La API responde explícitamente: "Parámetro \'cedula\' requerido" cuando se usa otro nombre.')

doc.add_heading('Problema 4: NoReverseMatch - namespace en redirect', level=2)
doc.add_paragraph(
    'Descripción: Al presionar el botón de retiro, Django lanzaba el error "NoReverseMatch: Reverse for '
          '\'dashboard\' not found". Esto ocurría porque la URL estaba configurada con namespace "combos" '
          'pero el redirect usaba solo "dashboard".'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se cambió redirect("dashboard") por redirect("combos:dashboard") para usar el namespace correcto.')

doc.add_heading('Problema 5: Campo unidad_adscripcion no existía en el modelo', level=2)
doc.add_paragraph(
    'Descripción: Cuando se descubrió que la API traía el campo "unidad_adscripcion", el modelo no tenía '
    'ese campo y por tanto no podía almacenarlo.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se agregó el campo al modelo, se ejecutó makemigrations (generó 0003_registroretiro_unidad_adscripcion.py) '
          'y migrate. Django añadió la columna a la tabla existente sin perder datos.')

doc.add_heading('Problema 6: Interfaz demasiado compleja inicialmente', level=2)
doc.add_paragraph(
    'Descripción: La primera versión del dashboard tenía tres tarjetas separadas, formulario de creación '
    'en la misma página, y era confusa. El cliente quería algo más simple.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se rediseñó completamente el dashboard: buscador arriba, datos de la persona en tarjetas '
          'horizontales (5 campos), y abajo un botón verde grande para confirmar el retiro. Se eliminó '
          'el proceso de asignación de combos que el cliente no necesitaba.')

doc.add_heading('Problema 7: El modelo requería un Combo asignado', level=2)
doc.add_paragraph(
    'Descripción: El ForeignKey combo era obligatorio (null=False). Al crear registros directamente '
          'sin asignar combo específico, la base de datos rechazaba la inserción.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se modificó el campo a null=True, blank=True, permitiendo registros sin combo asignado. '
          'Se generó una nueva migración para aplicar el cambio.')

doc.add_heading('Problema 8: Migración de SQLite3 a PostgreSQL', level=2)
doc.add_paragraph(
    'Descripción: El proyecto inicialmente usaba SQLite3 (db.sqlite3). Para un entorno de producción '
    'más robusto, se requirió migrar a PostgreSQL 16.9.'
)
p = doc.add_paragraph()
run = p.add_run('Solución: ')
run.font.bold = True
p.add_run('Se siguieron estos pasos:\n'
          '1. Se creó la base de datos en PostgreSQL: "CREATE DATABASE combo_retiro_db"\n'
          '2. Se instaló el driver psycopg2-binary: "pip install psycopg2-binary"\n'
          '3. Se actualizó config/settings/base.py cambiando el ENGINE a postgresql\n'
          '4. Se configuró USER: postgres, PASSWORD: 123456, HOST: localhost, PORT: 5432\n'
          '5. Se ejecutó "python manage.py migrate" creando las 12 tablas en PostgreSQL\n'
          '6. Se verificó que todas las tablas se crearon correctamente\n'
          '7. Se reinició el servidor para usar la nueva base de datos')

doc.add_page_break()

# ============================================================
# CAPÍTULO 12: FLUJO COMPLETO
# ============================================================
doc.add_heading('12. Flujo Completo de la Aplicación', level=1)
add_horizontal_line(doc)

doc.add_heading('12.1 Flujo de Retiro de Combo', level=2)
doc.add_paragraph(
    'El flujo completo desde que el operador recibe una cédula hasta que confirma el retiro:'
)

flujos = [
    ('Paso 1', 'El operador ingresa la cédula en el buscador y presiona "Buscar"'),
    ('Paso 2', 'Django envía la cédula a http://carnet.mppt.gob.ve/api_siges.php?cedula=XXX'),
    ('Paso 3', 'La API retorna los datos: nomper, apeper, cedper, unidad_adscripcion, descar'),
    ('Paso 4', 'Django procesa la respuesta y extrae los 5 campos relevantes'),
    ('Paso 5', 'Se muestran los datos en tarjetas: Cédula, Nombre, Apellido, Unidad, Cargo'),
    ('Paso 6', 'Debajo aparece el botón verde "YA RETIRÓ SU COMBO"'),
    ('Paso 7', 'Al presionar el botón, se envía POST a MarcarRetiroView'),
    ('Paso 8', 'La vista crea RegistroRetiro con los datos de la persona'),
    ('Paso 9', 'Llama a registro.marcar_retiro() que establece retirado=True y fecha_retiro=ahora'),
    ('Paso 10', 'Muestra mensaje de éxito y redirige al dashboard'),
]

for paso, desc in flujos:
    p = doc.add_paragraph()
    run = p.add_run(f'{paso}: ')
    run.font.bold = True
    p.add_run(desc)

doc.add_heading('12.2 Flujo de Reportes', level=2)
doc.add_paragraph(
    'Para generar reportes y exportar:'
)
doc.add_paragraph('Ir a la sección "Reportes" desde la navegación', style='List Number')
doc.add_paragraph('Aplicar filtros: cédula, estado, combo, rango de fechas', style='List Number')
doc.add_paragraph('Ver estadísticas: total de registros, retirados y pendientes', style='List Number')
doc.add_paragraph('Presionar "Exportar Excel" para descargar el archivo filtrado', style='List Number')

doc.add_page_break()

# ============================================================
# CAPÍTULO 13: DEPENDENCIAS
# ============================================================
doc.add_heading('13. Dependencias y Requisitos', level=1)
add_horizontal_line(doc)

doc.add_heading('13.1 requirements.txt', level=2)
add_code_block(doc, '''Django>=4.2,<5.1        # Framework web principal
openpyxl>=3.1.0          # Generación de archivos Excel
requests>=2.31.0         # Consumo de API HTTP
psycopg2-binary>=2.9.9   # Driver para PostgreSQL''')

doc.add_heading('13.2 Dependencias del Frontend (CDN)', level=2)
doc.add_paragraph('Bootstrap 5.3.0 - Framework CSS para interfaz responsive', style='List Bullet')
doc.add_paragraph('Bootstrap Icons 1.11.0 - Iconografía', style='List Bullet')

doc.add_heading('13.3 Requisitos del Sistema', level=2)
add_table_with_style(doc,
    ['Requisito', 'Detalle'],
    [
        ['Python', '3.12 o superior'],
        ['PostgreSQL', '16.x (corriendo en puerto 5432)'],
        ['Sistema Operativo', 'Linux (probado en Linux Mint/Ubuntu)'],
        ['Puerto Django', '8001 (disponible, no en uso por otro servicio)'],
        ['Conexión a Internet', 'Necesaria para consumir la API del carnet'],
        ['Navegador', 'Chrome, Firefox, Edge (moderno)'],
    ]
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 14: EJECUCIÓN
# ============================================================
doc.add_heading('14. Cómo Ejecutar el Proyecto', level=1)
add_horizontal_line(doc)

doc.add_heading('14.1 Base de Datos PostgreSQL', level=2)
doc.add_paragraph(
    'El proyecto usa PostgreSQL 16.9 como base de datos principal. La configuración es:'
)
add_code_block(doc, '''DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'combo_retiro_db',
        'USER': 'postgres',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}''')

doc.add_paragraph('Tablas creadas (12):', style='List Bullet')
doc.add_paragraph('combos_combo - Tipos de combos disponibles', style='List Bullet')
doc.add_paragraph('combos_registroretiro - Registros de retiro de combos', style='List Bullet')
doc.add_paragraph('django_admin_log, auth_user, auth_group, sessions, etc.', style='List Bullet')

doc.add_heading('14.2 Instalación desde Cero', level=2)
add_code_block(doc, '''# 1. Asegurarse de que PostgreSQL está corriendo
sudo systemctl status postgresql

# 2. Crear la base de datos
sudo -u postgres psql -c "CREATE DATABASE combo_retiro_db;"

# 3. Navegar al directorio del proyecto
cd /home/usuario/Escritorio/Proyectos/combo-retiro-system

# 4. Crear entorno virtual (si no existe)
python3 -m venv venv

# 5. Activar entorno virtual
source venv/bin/activate

# 6. Instalar dependencias
pip install -r requirements.txt

# 7. Ejecutar migraciones
python manage.py makemigrations
python manage.py migrate

# 8. Iniciar servidor
python manage.py runserver 8001

# 9. Acceder desde el navegador
# http://localhost:8001''')

doc.add_heading('14.3 Comandos Útiles', level=2)
add_table_with_style(doc,
    ['Comando', 'Propósito'],
    [
        ['python manage.py runserver 8001', 'Iniciar servidor de desarrollo'],
        ['python manage.py makemigrations', 'Crear migraciones tras cambiar modelos'],
        ['python manage.py migrate', 'Aplicar migraciones a la BD'],
        ['python manage.py createsuperuser', 'Crear usuario admin'],
        ['python manage.py shell', 'Abrir consola Python con Django cargado'],
        ['kill <PID>', 'Detener el servidor (los PIDs aparecen al iniciar)'],
    ]
)

doc.add_heading('14.4 Acceso al Panel de Administración', level=2)
doc.add_paragraph(
    'Tras crear un superusuario con "python manage.py createsuperuser", '
    'se puede acceder a http://localhost:8001/admin para gestionar combos y registros '
    'desde la interfaz administrativa de Django.'
)

doc.add_page_break()

# ============================================================
# CAPÍTULO 15: CONCLUSIONES
# ============================================================
doc.add_heading('15. Conclusiones y Lecciones Aprendidas', level=1)
add_horizontal_line(doc)

doc.add_heading('15.1 Arquitectura del Proyecto', level=2)
doc.add_paragraph(
    'El proyecto demuestra un uso eficiente de Django para resolver un problema específico de forma '
    'directa. Se aprovecharon las Class-Based Views (CBVs) para organizar la lógica, los modelos de '
    'Django ORM para manejar la base de datos sin SQL directo, y el sistema de templates con herencia '
    'para mantener una interfaz consistente.'
)

doc.add_heading('15.2 Integración con APIs Externas', level=2)
doc.add_paragraph(
    'La experiencia confirmó la importancia de probar la API real antes de asumir su estructura. '
    'El principal error fue asumir que los campos venían en la raíz del JSON cuando en realidad '
    'estaban anidados dentro de la clave "datos". La lección es: siempre inspeccionar la respuesta '
    'real de la API antes de escribir el código de mapeo.'
)

doc.add_heading('15.3 Iteración Basada en Feedback', level=2)
doc.add_paragraph(
    'El sistema pasó por múltiples iteraciones basadas en los requerimientos cambiantes del cliente:'
)
doc.add_paragraph('Primero: buscador con formulario completo de creación', style='List Bullet')
doc.add_paragraph('Segundo: simplificación a solo 5 campos de la API', style='List Bullet')
doc.add_paragraph('Tercero: eliminación del proceso de asignación, retiro directo con un botón', style='List Bullet')
doc.add_paragraph(
    'Esto demuestra la importancia de mantener el código flexible y no sobre-ingenierizar desde el inicio.'
)

doc.add_heading('15.4 Buenas Prácticas Aplicadas', level=2)
doc.add_paragraph('Separación de responsabilidades: models, views, services, templates', style='List Bullet')
doc.add_paragraph('Configuración modular con settings separados por entorno', style='List Bullet')
doc.add_paragraph('Manejo de errores en la comunicación con APIs externas', style='List Bullet')
doc.add_paragraph('Uso de migrations para evolución controlada de la base de datos', style='List Bullet')
doc.add_paragraph('Namespacing en URLs para evitar conflictos', style='List Bullet')
doc.add_paragraph('Métodos en los modelos para centralizar lógica de negocio (marcar_retiro)', style='List Bullet')

doc.add_heading('15.5 Posibles Mejoras Futuras', level=2)
doc.add_paragraph('Implementar autenticación de usuarios para el operador', style='List Bullet')
doc.add_paragraph('Agregar historial de retiros por persona', style='List Bullet')
doc.add_paragraph('Dashboard con gráficos de retiros por día/semana/mes', style='List Bullet')
doc.add_paragraph('Notificaciones por email al retirar combo', style='List Bullet')
doc.add_paragraph('Deploy con Gunicorn + Nginx', style='List Bullet')

doc.add_heading('15.6 Migración a PostgreSQL Completada', level=2)
doc.add_paragraph(
    'Durante la evolución del proyecto, se migró exitosamente de SQLite3 a PostgreSQL 16.9. '
    'Esta migración permitió tener un entorno de base de datos más robusto y escalable, '
    'adecuado para producción. PostgreSQL ofrece mejor concurrencia, transacciones ACID completas, '
    'y mejor manejo de datos en entornos multiusuario.'
)

# ============================================================
# GUARDAR DOCUMENTO
# ============================================================
output_path = '/home/usuario/Escritorio/Documentacion_Sistema_Retiro_Combo.docx'
doc.save(output_path)
print(f'Documento guardado exitosamente en: {output_path}')

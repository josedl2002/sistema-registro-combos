"""
Services for combos app.

Responsabilidades:
  - Conexión y consulta a la base de datos externa mppt_2026
  - Sincronización de datos de trabajadores
  - Exportación de reportes a Excel
"""
import logging
from contextlib import contextmanager
from typing import Any, Optional, Tuple

import psycopg2
import psycopg2.extras
from django.http import HttpResponse
from django.utils import timezone
from django.conf import settings
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .models import RegistroRetiro, Trabajador, Combo

logger = logging.getLogger(__name__)


@contextmanager
def _mppt_cursor():
    """
    Context manager para conexión segura a la base de datos mppt_2026.
    
    Maneja automáticamente:
    - Apertura y cierre de conexión
    - Commit en caso de éxito
    - Rollback en caso de error
    - Logging de errores de conexión
    """
    conn = None
    try:
        conn = psycopg2.connect(**settings.MPPT_DB_CONFIG)
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
            yield cursor
            conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f'Error conectando a base de datos mppt_2026: {e}')
        raise
    finally:
        if conn:
            conn.close()


class DBPersonalClient:
    """
    Cliente para consultar y sincronizar datos desde la base de datos mppt_2026.
    
    Esta clase encapsula toda la lógica de acceso a la BD externa,
    permitiendo que el resto de la aplicación no dependa de psycopg2 directamente.
    """

    def buscar_por_cedula(self, cedula: str) -> Optional[dict[str, Any]]:
        """
        Busca una persona por cédula en la base de datos mppt_2026.
        
        Args:
            cedula: Número de cédula (acepta formatos con V-, puntos, guiones)
            
        Returns:
            dict con los datos de la persona o None si no se encuentra
        """
        # Normalizar cédula: quitar V-, puntos, espacios, guiones
        cedula_limpia = ''.join(filter(str.isdigit, cedula))
        if not cedula_limpia:
            logger.warning("Cédula inválida o vacía recibida: %s", cedula)
            return None

        try:
            with _mppt_cursor() as cursor:
                # Búsqueda DIRECTA por cedper en carnet_datos
                # ORDER BY determinista: activos primero, luego por fecha más reciente
                cursor.execute("""
                    SELECT
                        cd.cedper,
                        cd.nomper,
                        cd.apeper,
                        cd.telmovper,
                        cd.telhabper,
                        cd.coreleper,
                        cd.unidad_adscripcion,
                        cd.descar AS cargo,
                        cd.fecingper,
                        cd.estatus_nomina
                    FROM carnet_datos cd
                    WHERE CAST(cd.cedper AS TEXT) = %s
                    ORDER BY
                        CASE 
                            WHEN cd.estatus_nomina IN ('A', 'ACTIVO', '1', 'VIGENTE', '00') 
                            THEN 0 ELSE 1 
                        END,
                        cd.fecingper DESC,
                        cd.codnom DESC
                    LIMIT 1
                """, [cedula_limpia])

                row = cursor.fetchone()
                if not row:
                    return None

                nomper = (row.get('nomper') or '').strip()
                apeper = (row.get('apeper') or '').strip()

                return {
                    'cedula': str(row.get('cedper', '')).strip(),
                    'nombre': nomper,
                    'apellido': apeper,
                    'nombre_completo': f"{nomper} {apeper}".strip(),
                    'unidad_adscripcion': (row.get('unidad_adscripcion') or '').strip(),
                    'telefono': (row.get('telmovper') or row.get('telhabper') or '').strip() or None,
                    'telefono_habitacion': (row.get('telhabper') or '').strip() or None,
                    'email': (row.get('coreleper') or '').strip() or None,
                    'cargo': (row.get('cargo') or '').strip(),
                    'fecha_ingreso': row.get('fecingper', ''),
                    'estatus_nomina': row.get('estatus_nomina', ''),
                }

        except psycopg2.OperationalError as e:
            logger.error("❌ Error de conexión a mppt_2026: %s", e)
            if settings.DEBUG:
                raise  # En desarrollo, mostrar el error real
            return None
        except Exception as e:
            logger.error(
                "❌ Error inesperado buscando cédula %s: %s", 
                cedula_limpia, e, exc_info=True
            )
            return None

    def sincronizar_trabajador(self, cedula: str) -> Tuple[Optional[dict], Optional[str], Optional[Trabajador]]:
        """
        Busca en MPPT y crea/actualiza el trabajador en la base de datos local.
        
        Args:
            cedula: Número de cédula a sincronizar
            
        Returns:
            Tuple de (persona_data, error_message, trabajador_obj):
            - persona_data: dict con los datos de MPPT o None
            - error_message: str con mensaje de error o None si éxito
            - trabajador_obj: instancia de Trabajador o None si no se encontró
        """
        persona_data = self.buscar_por_cedula(cedula)
        if not persona_data:
            return None, "Persona no encontrada en la base de datos MPPT", None
        
        try:
            # Get or create con actualización automática de datos
            trabajador, creado = Trabajador.objects.get_or_create(
                cedula=persona_data['cedula'],
                defaults={
                    'nombre': persona_data['nombre'],
                    'apellido': persona_data['apellido'],
                    'telefono': persona_data['telefono'] or '',
                    'email': persona_data['email'] or '',
                    'unidad_adscripcion': persona_data['unidad_adscripcion'] or '',
                    'cargo': persona_data['cargo'] or '',
                    'fuente': 'mppt_db',
                }
            )
            
            if not creado:
                # Actualizar datos si hubo cambios en la fuente externa
                trabajador.actualizar_desde_mppt(persona_data)
            
            return persona_data, None, trabajador
            
        except Exception as e:
            logger.error(f"Error sincronizando trabajador {cedula}: {e}", exc_info=True)
            return persona_data, f"Error guardando en base de datos local: {str(e)}", None


# Instancia singleton para reutilizar la conexión
db_personal_client = DBPersonalClient()


def exportar_a_excel(queryset) -> HttpResponse:
    """
    Exporta un queryset de RegistroRetiro a archivo Excel con formato profesional.
    
    Args:
        queryset: QuerySet de RegistroRetiro con select_related('trabajador', 'combo')
        
    Returns:
        HttpResponse con el archivo Excel listo para descarga
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte de Retiros"

    # === Estilos ===
    header_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
    header_fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell_alignment = Alignment(vertical='center', wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    # === Título principal ===
    ws.merge_cells('A1:H1')
    title_cell = ws['A1']
    title_cell.value = 'Reporte de Retiro de Combos'
    title_cell.font = Font(name='Calibri', bold=True, size=14, color='1E40AF')
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # === Fecha de generación ===
    ws.merge_cells('A2:H2')
    date_cell = ws['A2']
    date_cell.value = f'Generado: {timezone.now().strftime("%d/%m/%Y %H:%M:%S")}'
    date_cell.font = Font(name='Calibri', italic=True, size=10, color='6B7280')
    date_cell.alignment = Alignment(horizontal='center')

    # === Encabezados de columnas ===
    headers = [
        '#',
        'Cédula',
        'Trabajador',
        'Unidad Adscripción',
        'Cargo',
        'Combo',
        'Fecha y Hora de Retiro',
        'Observaciones',
    ]

    row_num = 4
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=row_num, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # === Datos del reporte ===
    for idx, registro in enumerate(queryset, 1):
        row_num += 1
        data = [
            idx,
            registro.trabajador.cedula,
            registro.trabajador.nombre_completo,
            registro.trabajador.unidad_adscripcion or '',
            registro.trabajador.cargo or '',
            registro.combo.nombre,
            registro.fecha_retiro.strftime('%d/%m/%Y %H:%M:%S'),
            registro.observaciones or '',
        ]

        for col_num, value in enumerate(data, 1):
            cell = ws.cell(row=row_num, column=col_num, value=value)
            cell.alignment = cell_alignment
            cell.border = thin_border

    # === Ajuste de ancho de columnas ===
    column_widths = [6, 15, 35, 40, 25, 20, 22, 35]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # === Congelar paneles y filtro automático ===
    ws.freeze_panes = 'A5'
    ws.auto_filter.ref = f'A4:H{row_num}'

    # === Respuesta HTTP para descarga ===
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f"reporte_combos_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    wb.save(response)
    return response
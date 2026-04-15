"""
Services for combos app.
"""
import io
import logging
from typing import Any, Optional
from django.http import HttpResponse
from django.utils import timezone
from django.conf import settings
import requests
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from .models import RegistroRetiro

logger = logging.getLogger(__name__)

# API Configuration
API_CARNET_BASE_URL = getattr(settings, 'API_CARNET_BASE_URL', 'http://carnet.mppt.gob.ve/api_siges.php')


class APICarnetClient:
    """Client for consuming the carnet.mppt.gob.ve API."""

    def __init__(self, base_url: str = API_CARNET_BASE_URL):
        self.base_url = base_url
        self.timeout = 10  # seconds

    def buscar_por_cedula(self, cedula: str) -> Optional[dict[str, Any]]:
        """
        Search person by cedula in the carnet API.
        
        Returns dict with person data or None if not found.
        """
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
            
            # API returns: {"status": "exito", "datos": {...}}
            if data.get('status') == 'exito' and 'datos' in data:
                return self._procesar_respuesta(data['datos'])
            
            return None
            
        except requests.exceptions.Timeout:
            logger.error(f'Timeout al buscar cédula {cedula} en API carnet')
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f'Error conectando con API carnet: {e}')
            return None
        except (ValueError, KeyError) as e:
            logger.error(f'Error procesando respuesta de API carnet: {e}')
            return None

    def _es_respuesta_valida(self, data: Any) -> bool:
        """Check if the API response is valid."""
        # API returns data inside "datos" key
        if isinstance(data, dict):
            return 'nomper' in data or 'apeper' in data
        return False

    def _procesar_respuesta(self, data: Any) -> dict[str, Any]:
        """
        Process the API response into a standardized format.
        
        API fields: nomper, apeper, cedper, unidad_adscripcion, etc.
        """
        nomper = data.get('nomper', '')
        apeper = data.get('apeper', '')
        
        return {
            'cedula': data.get('cedper', ''),
            'nombre': nomper,
            'apellido': apeper,
            'nombre_completo': f"{nomper} {apeper}".strip(),
            'unidad_adscripcion': data.get('unidad_adscripcion', ''),
            'telefono': data.get('telmovper') or data.get('telhabper', ''),
            'telefono_habitacion': data.get('telhabper', ''),
            'email': data.get('coreleper', ''),
            'cargo': data.get('descar', ''),
            'nomina': data.get('nomina', ''),
            'sede': data.get('sede', ''),
            'fecha_ingreso': data.get('fecingper', ''),
            'estatus': data.get('estatus_nomina', ''),
            'data_completa': data,
        }

    def _construir_nombre_completa(self, data: dict) -> str:
        """Build full name from API response fields."""
        nomper = data.get('nomper', '')
        apeper = data.get('apeper', '')
        return f"{nomper} {apeper}".strip()


# Singleton instance
api_carnet_client = APICarnetClient()


def exportar_a_excel(queryset) -> HttpResponse:
    """Export queryset to Excel file with formatting."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte de Retiros"

    # Styles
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

    # Title
    ws.merge_cells('A1:J1')
    title_cell = ws['A1']
    title_cell.value = 'Reporte de Retiro de Combos'
    title_cell.font = Font(name='Calibri', bold=True, size=14, color='1E40AF')
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # Generated date
    ws.merge_cells('A2:J2')
    date_cell = ws['A2']
    date_cell.value = f'Generado: {timezone.now().strftime("%d/%m/%Y %H:%M:%S")}'
    date_cell.font = Font(name='Calibri', italic=True, size=10, color='6B7280')
    date_cell.alignment = Alignment(horizontal='center')

    # Headers
    headers = [
        'ID',
        'Cédula',
        'Nombre Completo',
        'Unidad Adscripción',
        'Teléfono',
        'Combo',
        'Fecha Registro',
        'Fecha Retiro',
        'Estado',
        'A Tiempo',
        'Observaciones',
    ]

    row_num = 4
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=row_num, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # Data
    for registro in queryset:
        row_num += 1
        fecha_retiro_str = (
            registro.fecha_retiro.strftime('%d/%m/%Y %H:%M')
            if registro.fecha_retiro
            else 'N/A'
        )

        data = [
            registro.id,
            registro.cedula,
            registro.nombre_completo,
            registro.unidad_adscripcion or '',
            registro.telefono or '',
            registro.combo.nombre,
            registro.fecha_registro.strftime('%d/%m/%Y %H:%M'),
            fecha_retiro_str,
            'Retirado' if registro.retirado else 'Pendiente',
            'Sí' if registro.esta_a_tiempo else 'No',
            registro.observaciones or '',
        ]

        for col_num, value in enumerate(data, 1):
            cell = ws.cell(row=row_num, column=col_num, value=value)
            cell.alignment = cell_alignment
            cell.border = thin_border

            # Color code status
            if col_num == 8:  # Estado column
                if value == 'Retirado':
                    cell.fill = PatternFill(start_color='D1FAE5', end_color='D1FAE5', fill_type='solid')
                    cell.font = Font(color='065F46')
                else:
                    cell.fill = PatternFill(start_color='FEF3C7', end_color='FEF3C7', fill_type='solid')
                    cell.font = Font(color='92400E')

    # Column widths
    column_widths = [6, 15, 30, 30, 15, 20, 20, 20, 12, 10, 35]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # Freeze panes
    ws.freeze_panes = 'A5'

    # Auto filter
    ws.auto_filter.ref = f'A4:K{row_num}'

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f"reporte_combos_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    wb.save(response)
    return response

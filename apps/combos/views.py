"""
Views for combo retiro system.
"""
from typing import Any
from django.db.models import Q, QuerySet, Count
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.views.generic import ListView, View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from datetime import date, datetime

from .models import Combo, RegistroRetiro
from .forms import RegistroForm, BusquedaForm
from .services import exportar_a_excel, api_carnet_client


class DashboardView(View):
    """Main dashboard for searching and marking combo pickups."""

    template_name = 'combos/dashboard.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        cedula = ''
        persona_data = None
        registro = None

        return render(request, self.template_name, {
            'cedula': cedula,
            'persona_data': persona_data,
            'registro': registro,
        })

    def post(self, request: HttpRequest) -> HttpResponse:
        cedula = request.POST.get('cedula', '').strip()

        if not cedula:
            messages.error(request, 'Ingrese una cédula para buscar')
            return render(request, self.template_name, {
                'cedula': cedula,
                'persona_data': None,
                'registro': None,
            })

        # Search in the carnet API
        persona_data = api_carnet_client.buscar_por_cedula(cedula)

        registro = None
        if persona_data:
            # Check if there's already a registro for this cedula
            registro = RegistroRetiro.objects.filter(
                cedula__icontains=cedula
            ).select_related('combo').order_by('-fecha_registro').first()

        return render(request, self.template_name, {
            'cedula': cedula,
            'persona_data': persona_data,
            'registro': registro,
        })


class MarcarRetiroView(View):
    """Create a record and mark a combo as picked up directly."""

    def post(self, request: HttpRequest, cedula: str, nombre: str, unidad: str, cargo: str) -> HttpResponse:
        # Check if there's already a record for this cedula
        registro = RegistroRetiro.objects.filter(
            cedula__iexact=cedula.strip()
        ).order_by('-fecha_registro').first()

        if registro and registro.retirado:
            messages.warning(request, 'Esta persona ya retiró su combo previamente.')
        else:
            if not registro:
                # Create the record directly
                registro = RegistroRetiro.objects.create(
                    cedula=cedula.strip(),
                    nombre_completo=nombre,
                    unidad_adscripcion=unidad,
                    combo_id=Combo.objects.first().id if Combo.objects.exists() else None,
                )
            
            registro.marcar_retiro()
            messages.success(
                request,
                f'✅ {nombre} - Combo retirado exitosamente a las {registro.fecha_retiro.strftime("%H:%M")}'
            )

        return redirect('combos:dashboard')


class CrearRegistroView(View):
    """Create a new combo pickup registration."""

    def get(self, request: HttpRequest) -> HttpResponse:
        cedula = request.GET.get('cedula', '')
        nombre = request.GET.get('nombre', '')
        unidad = request.GET.get('unidad', '')
        telefono = request.GET.get('telefono', '')
        
        return render(request, 'combos/crear_registro.html', {
            'cedula': cedula,
            'nombre': nombre,
            'unidad': unidad,
            'telefono': telefono,
            'combos': Combo.objects.all(),
        })

    def post(self, request: HttpRequest) -> HttpResponse:
        cedula = request.POST.get('cedula', '').strip()
        
        form = RegistroForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Registro creado exitosamente.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Error al crear el registro. Verifique los datos.')

        return render(request, 'combos/crear_registro.html', {
            'cedula': cedula,
            'nombre': request.POST.get('nombre_completo', ''),
            'unidad': request.POST.get('unidad_adscripcion', ''),
            'combos': Combo.objects.all(),
            'form': form,
        })


class ReportesView(ListView):
    """Reports view with filtering and Excel export."""

    model = RegistroRetiro
    template_name = 'combos/reportes.html'
    context_object_name = 'registros'
    paginate_by = 50

    def get_queryset(self) -> QuerySet:
        queryset = RegistroRetiro.objects.select_related('combo').all()

        # Filter by cedula
        cedula = self.request.GET.get('cedula', '').strip()
        if cedula:
            queryset = queryset.filter(cedula__icontains=cedula)

        # Filter by status
        retirado = self.request.GET.get('retirado')
        if retirado is not None and retirado != '':
            queryset = queryset.filter(retirado=retirado == 'True')

        # Filter by combo
        combo_id = self.request.GET.get('combo_id')
        if combo_id:
            queryset = queryset.filter(combo_id=combo_id)

        # Filter by date range
        fecha_desde = self.request.GET.get('fecha_desde')
        if fecha_desde:
            queryset = queryset.filter(fecha_registro__date__gte=fecha_desde)

        fecha_hasta = self.request.GET.get('fecha_hasta')
        if fecha_hasta:
            queryset = queryset.filter(fecha_registro__date__lte=fecha_hasta)

        return queryset.order_by('-fecha_registro')

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context['combos'] = Combo.objects.all()
        context['filtros'] = self.request.GET

        # Statistics
        registros = self.get_queryset()
        context['estadisticas'] = {
            'total': registros.count(),
            'retirados': registros.filter(retirado=True).count(),
            'pendientes': registros.filter(retirado=False).count(),
        }

        return context


class ExportarExcelView(View):
    """Export filtered data to Excel."""

    def get(self, request: HttpRequest) -> HttpResponse:
        # Get same filters as reports
        queryset = RegistroRetiro.objects.select_related('combo').all()

        cedula = request.GET.get('cedula', '').strip()
        if cedula:
            queryset = queryset.filter(cedula__icontains=cedula)

        retirado = request.GET.get('retirado')
        if retirado is not None and retirado != '':
            queryset = queryset.filter(retirado=retirado == 'True')

        combo_id = request.GET.get('combo_id')
        if combo_id:
            queryset = queryset.filter(combo_id=combo_id)

        fecha_desde = request.GET.get('fecha_desde')
        if fecha_desde:
            queryset = queryset.filter(fecha_registro__date__gte=fecha_desde)

        fecha_hasta = request.GET.get('fecha_hasta')
        if fecha_hasta:
            queryset = queryset.filter(fecha_registro__date__lte=fecha_hasta)

        queryset = queryset.order_by('-fecha_registro')

        response = exportar_a_excel(queryset)
        return response


class BuscarCedulaAPIView(View):
    """API endpoint to search person by cedula in carnet.mppt.gob.ve"""

    def get(self, request: HttpRequest) -> JsonResponse:
        cedula = request.GET.get('cedula', '').strip()

        if not cedula:
            return JsonResponse({
                'success': False,
                'error': 'Cédula no proporcionada'
            }, status=400)

        # Search in the carnet API
        persona_data = api_carnet_client.buscar_por_cedula(cedula)

        if persona_data:
            return JsonResponse({
                'success': True,
                'data': persona_data,
            })

        return JsonResponse({
            'success': False,
            'error': 'Persona no encontrada en el sistema'
        }, status=404)

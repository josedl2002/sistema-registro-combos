"""
Views for combo retiro system.

Vistas principales:
  - DashboardView: Búsqueda por cédula y registro de retiros
  - MarcarRetiroView: Endpoint para procesar el retiro de un combo
  - ReportesView: Listado filtrado con paginación y estadísticas
  - ExportarExcelView: Exportación de datos filtrados a Excel
  - BuscarCedulaAPIView: Endpoint AJAX para búsqueda asíncrona
"""
from typing import Any
from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.views.generic import ListView, View
from django.db import transaction, IntegrityError

from .models import Combo, Trabajador, RegistroRetiro
from .forms import BusquedaForm
from .services import exportar_a_excel, db_personal_client


class DashboardView(View):
    """Vista principal del dashboard para búsqueda y registro de retiros."""
    template_name = 'combos/dashboard.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        combo_activo = Combo.objects.filter(activo=True).order_by('nombre').first()
        
        puede_retirar = combo_activo is not None

        return render(request, self.template_name, {
            'cedula': '',
            'persona_data': None,
            'trabajador': None,
            'ya_retiro': False,
            'combo_retirado': None,
            'combo_activo': combo_activo,
            'puede_retirar': puede_retirar,
        })

    def post(self, request: HttpRequest) -> HttpResponse:
        cedula = request.POST.get('cedula', '').strip()

        if not cedula:
            messages.error(request, 'Ingrese una cédula para buscar')
            combo_activo = Combo.objects.filter(activo=True).order_by('nombre').first()
            puede_retirar = combo_activo is not None
            return render(request, self.template_name, {
                'cedula': cedula,
                'persona_data': None,
                'trabajador': None,
                'ya_retiro': False,
                'combo_retirado': None,
                'combo_activo': combo_activo,
                'puede_retirar': puede_retirar,
            })

        persona_data, error, trabajador = db_personal_client.sincronizar_trabajador(cedula)
        
        if error:
            messages.error(request, error)
            combo_activo = Combo.objects.filter(activo=True).order_by('nombre').first()
            puede_retirar = combo_activo is not None
            return render(request, self.template_name, {
                'cedula': cedula,
                'persona_data': None,
                'trabajador': None,
                'ya_retiro': False,
                'combo_retirado': None,
                'combo_activo': combo_activo,
                'puede_retirar': puede_retirar,
            })

        combo_activo = Combo.objects.filter(activo=True).order_by('nombre').first()

        combo_retirado = None
        if trabajador and combo_activo:
            registro_existente = RegistroRetiro.objects.filter(
                trabajador=trabajador,
                combo=combo_activo
            ).first()
            if registro_existente:
                combo_retirado = registro_existente.combo

        puede_retirar = combo_activo is not None and combo_retirado is None

        return render(request, self.template_name, {
            'cedula': cedula,
            'persona_data': persona_data,
            'trabajador': trabajador,
            'ya_retiro': False,
            'combo_retirado': combo_retirado,
            'combo_activo': combo_activo,
            'puede_retirar': puede_retirar,
        })


class MarcarRetiroView(View):
    """Vista para registrar el retiro de un combo por un trabajador."""

    @transaction.atomic
    def post(self, request: HttpRequest, cedula: str, combo_id: int) -> HttpResponse:
        trabajador = get_object_or_404(Trabajador, cedula__iexact=cedula.strip())
        combo = get_object_or_404(Combo, id=combo_id, activo=True)

        try:
            registro = RegistroRetiro.objects.create(
                trabajador=trabajador,
                combo=combo,
                fecha_retiro=timezone.now(),
                operador=request.user.username if request.user.is_authenticated else 'sistema',
            )
        except IntegrityError:
            messages.warning(
                request, 
                f'⚠️ {trabajador.nombre_completo} ya tiene registrado el retiro de "{combo.nombre}".'
            )
            return redirect('combos:dashboard')
        
        messages.success(
            request,
            f'✅ {trabajador.nombre_completo} - Combo "{combo.nombre}" retirado exitosamente a las {registro.fecha_retiro:%H:%M}'
        )
        return redirect('combos:dashboard')


class ReportesView(ListView):
    """Vista de reportes con filtrado avanzado y paginación."""
    model = RegistroRetiro
    template_name = 'combos/reportes.html'
    context_object_name = 'registros'
    paginate_by = 50

    def get_queryset(self) -> QuerySet:
        queryset = RegistroRetiro.objects.select_related('trabajador', 'combo').all()

        cedula = self.request.GET.get('cedula', '').strip()
        if cedula:
            queryset = queryset.filter(trabajador__cedula__icontains=cedula)

        combo_id = self.request.GET.get('combo_id')
        if combo_id and combo_id.isdigit():
            queryset = queryset.filter(combo_id=int(combo_id))

        fecha_desde = self.request.GET.get('fecha_desde')
        if fecha_desde:
            queryset = queryset.filter(fecha_retiro__date__gte=fecha_desde)

        fecha_hasta = self.request.GET.get('fecha_hasta')
        if fecha_hasta:
            queryset = queryset.filter(fecha_retiro__date__lte=fecha_hasta)

        return queryset.order_by('-fecha_retiro')

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context['combos'] = Combo.objects.all()
        context['filtros'] = self.request.GET

        registros = self.object_list or self.get_queryset()
        context['estadisticas'] = {
            'total_registros': registros.count(),
            'combos_disponibles': Combo.objects.filter(activo=True).count(),
            'trabajadores_unicos': registros.values('trabajador').distinct().count(),
        }
        context['trabajadores_total'] = Trabajador.objects.count()
        return context


class ExportarExcelView(View):
    """Vista para exportar los datos filtrados a archivo Excel."""

    def get(self, request: HttpRequest) -> HttpResponse:
        queryset = RegistroRetiro.objects.select_related('trabajador', 'combo').all()

        cedula = request.GET.get('cedula', '').strip()
        if cedula:
            queryset = queryset.filter(trabajador__cedula__icontains=cedula)

        combo_id = request.GET.get('combo_id')
        if combo_id and combo_id.isdigit():
            queryset = queryset.filter(combo_id=int(combo_id))

        fecha_desde = request.GET.get('fecha_desde')
        if fecha_desde:
            queryset = queryset.filter(fecha_retiro__date__gte=fecha_desde)

        fecha_hasta = request.GET.get('fecha_hasta')
        if fecha_hasta:
            queryset = queryset.filter(fecha_retiro__date__lte=fecha_hasta)

        queryset = queryset.order_by('-fecha_retiro')
        return exportar_a_excel(queryset)


class BuscarCedulaAPIView(View):
    """Endpoint API para búsqueda asíncrona de cédula (AJAX)."""

    def get(self, request: HttpRequest) -> JsonResponse:
        cedula = request.GET.get('cedula', '').strip()

        if not cedula:
            return JsonResponse({
                'success': False,
                'error': 'Cédula no proporcionada'
            }, status=400)

        persona_data = db_personal_client.buscar_por_cedula(cedula)

        if persona_data:
            combo_activo = Combo.objects.filter(activo=True).order_by('nombre').first()
            
            combo_retirado = None
            puede_retirar = False
            
            if combo_activo:
                try:
                    trabajador = Trabajador.objects.get(cedula__iexact=cedula)
                    registro_existente = RegistroRetiro.objects.filter(
                        trabajador=trabajador,
                        combo=combo_activo
                    ).first()
                    if registro_existente:
                        combo_retirado = registro_existente.combo
                    else:
                        puede_retirar = True
                except Trabajador.DoesNotExist:
                    puede_retirar = combo_activo is not None

            return JsonResponse({
                'success': True,
                'data': persona_data,
                'ya_retiro': False,
                'combo_retirado': combo_retirado.nombre if combo_retirado else None,
                'combo_activo': combo_activo.nombre if combo_activo else None,
                'puede_retirar': puede_retirar,
            })

        return JsonResponse({
            'success': False,
            'error': 'Persona no encontrada en el sistema'
        }, status=200)


# ============================================================================
# 🔹 Módulo de Gestión de Combos (Sin autenticación)
# ============================================================================

from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy


class ComboListView(ListView):
    """Lista todos los combos con su estado."""
    model = Combo
    template_name = 'combos/combo_list.html'
    context_object_name = 'combos'
    paginate_by = 20

    def get_queryset(self):
        return Combo.objects.all().order_by('-activo', 'nombre')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_combos'] = Combo.objects.count()
        context['combos_activos'] = Combo.objects.filter(activo=True).count()
        context['combos_inactivos'] = Combo.objects.filter(activo=False).count()
        return context


class ComboCreateView(CreateView):
    """Crea un nuevo combo. Si se marca como activo, desactiva los demás."""
    model = Combo
    template_name = 'combos/combo_form.html'
    fields = ['nombre', 'descripcion', 'activo']
    success_url = reverse_lazy('combos:combo_list')

    def form_valid(self, form):
        # Si el nuevo combo se crea como activo, el modelo desactivará los demás automáticamente
        if form.cleaned_data.get('activo'):
            messages.info(
                self.request, 
                'ℹ️ Al activar este combo, los demás combos activos han sido desactivados automáticamente.'
            )
        messages.success(self.request, f'✅ Combo "{form.instance.nombre}" creado exitosamente.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '❌ Error al crear el combo. Verifica los campos.')
        return super().form_invalid(form)


class ComboUpdateView(UpdateView):
    """Edita un combo existente. Si se activa, desactiva los demás."""
    model = Combo
    template_name = 'combos/combo_form.html'
    fields = ['nombre', 'descripcion', 'activo']
    success_url = reverse_lazy('combos:combo_list')

    def form_valid(self, form):
        if form.cleaned_data.get('activo'):
            messages.info(
                self.request,
                'ℹ️ Al activar este combo, los demás combos activos han sido desactivados automáticamente.'
            )
        messages.success(self.request, f'✅ Combo "{form.instance.nombre}" actualizado exitosamente.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, '❌ Error al actualizar el combo. Verifica los campos.')
        return super().form_invalid(form)


class ComboDeleteView(DeleteView):
    """Elimina un combo (solo si no tiene retiros)."""
    model = Combo
    template_name = 'combos/combo_confirm_delete.html'
    success_url = reverse_lazy('combos:combo_list')

    def delete(self, request, *args, **kwargs):
        combo = self.get_object()
        if combo.registros.exists():
            messages.error(
                request,
                f'⚠️ No se puede eliminar "{combo.nombre}" porque tiene {combo.registros.count()} retiro(s) registrado(s).'
            )
            return redirect('combos:combo_list')
        
        messages.success(request, f'🗑️ Combo "{combo.nombre}" eliminado exitosamente.')
        return super().delete(request, *args, **kwargs)


class EstadisticasView(View):
    """Vista de estadísticas con gráfica usando Plotly."""
    template_name = 'combos/estadisticas.html'
    
    def get(self, request: HttpRequest) -> HttpResponse:
        from django.db import connection
        import plotly.express as px
        import plotly.graph_objects as go
        from plotly.offline import plot
        
        query_retiros = """
            SELECT 
                t.unidad_adscripcion AS departamento,
                COUNT(r.id) AS total_retiros,
                COUNT(DISTINCT t.cedula) AS trabajadores
            FROM combos_registroretiro r
            JOIN combos_trabajador t ON r.trabajador_id = t.id
            WHERE t.unidad_adscripcion IS NOT NULL AND t.unidad_adscripcion != ''
            GROUP BY t.unidad_adscripcion
            ORDER BY total_retiros DESC
            LIMIT 10
        """
        
        with connection.cursor() as cursor:
            cursor.execute(query_retiros)
            retiros_data = cursor.fetchall()
        
        deptos_con_retiros = [
            {'departamento': r[0], 'total_retiros': r[1], 'trabajadores': r[2]}
            for r in retiros_data
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=[d['departamento'] for d in deptos_con_retiros],
            y=[d['total_retiros'] for d in deptos_con_retiros],
            marker_color='#667eea',
            text=[d['total_retiros'] for d in deptos_con_retiros],
            textposition='outside'
        ))
        
        fig.update_layout(
            title=dict(text='Oficinas con Retiros', font=dict(size=18)),
            xaxis_title='Oficina',
            yaxis_title='Total Retiros',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='white',
            height=400,
            margin=dict(l=50, r=50, t=60, b=80),
            showlegend=False
        )
        
        chart_html = plot(fig, output_type='div', include_plotlyjs=True, config={'displayModeBar': False, 'staticPlot': True})
        
        return render(request, self.template_name, {
            'chart_html': chart_html,
        })


class ComboToggleView(View):
    """Cambia el estado activo/inactivo de un combo. Solo 1 puede estar activo."""

    def post(self, request, pk):
        combo = get_object_or_404(Combo, pk=pk)
        
        if combo.activo:
            # Si ya está activo y se hace toggle → simplemente desactivar
            combo.activo = False
            combo.save(update_fields=['activo', 'fecha_actualizacion'])
            messages.success(request, f'❌ Combo "{combo.nombre}" desactivado.')
        else:
            # Si está inactivo y se hace toggle → activar ESTE y desactivar los demás
            combo.activo = True
            combo.save()  # Llama al save() personalizado que desactiva los otros
            messages.info(
                request, 
                f'✅ Combo "{combo.nombre}" activado. Los demás combos han sido desactivados.'
            )

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'activo': combo.activo,
                'nombre': combo.nombre,
                'otros_desactivados': combo.activo  # Indicador para UI
            })

        return redirect('combos:combo_list')
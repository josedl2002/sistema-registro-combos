"""
Admin configuration for combos app.
"""
from django.contrib import admin
from django.utils import timezone
from .models import Combo, RegistroRetiro


@admin.register(Combo)
class ComboAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']


@admin.register(RegistroRetiro)
class RegistroRetiroAdmin(admin.ModelAdmin):
    list_display = [
        'cedula',
        'nombre_completo',
        'unidad_adscripcion',
        'combo',
        'fecha_registro',
        'fecha_retiro',
        'retirado',
    ]
    list_filter = ['retirado', 'combo', 'fecha_registro']
    search_fields = ['cedula', 'nombre_completo', 'unidad_adscripcion']
    date_hierarchy = 'fecha_registro'
    actions = ['marcar_como_retirado']

    @admin.action(description='Marcar seleccionados como retirados')
    def marcar_como_retirado(self, request, queryset) -> None:
        actualizados = queryset.update(retirado=True, fecha_retiro=timezone.now())
        self.message_user(request, f'{actualizados} registros marcados como retirados.')

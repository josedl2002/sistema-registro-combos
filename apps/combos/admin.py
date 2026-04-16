"""
Admin configuration for combos app.
"""
from django.contrib import admin
from .models import Combo, Trabajador, RegistroRetiro


@admin.register(Trabajador)
class TrabajadorAdmin(admin.ModelAdmin):
    list_display = ['cedula', 'nombre', 'apellido', 'unidad_adscripcion', 'cargo', 'fuente', 'fecha_creacion']
    list_filter = ['fuente']
    search_fields = ['cedula', 'nombre', 'apellido']
    readonly_fields = ['fecha_creacion']


@admin.register(Combo)
class ComboAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre']


@admin.register(RegistroRetiro)
class RegistroRetiroAdmin(admin.ModelAdmin):
    list_display = [
        'trabajador',
        'combo',
        'fecha_retiro',
    ]
    list_filter = ['combo', 'fecha_retiro']
    search_fields = ['trabajador__cedula', 'trabajador__nombre', 'trabajador__apellido']
    date_hierarchy = 'fecha_retiro'
    readonly_fields = ['fecha_retiro']

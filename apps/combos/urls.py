"""
URL configuration for combos app.
"""
from django.urls import path
from . import views

app_name = 'combos'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('retiro/<str:cedula>/<path:nombre>/<path:unidad>/<path:cargo>/', views.MarcarRetiroView.as_view(), name='marcar_retiro'),
    path('reportes/', views.ReportesView.as_view(), name='reportes'),
    path('exportar/', views.ExportarExcelView.as_view(), name='exportar_excel'),
    path('api/buscar-cedula/', views.BuscarCedulaAPIView.as_view(), name='api_buscar_cedula'),
]

"""
URL configuration for combos app.
"""
from django.urls import path
from . import views

app_name = 'combos'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('retiro/<str:cedula>/<int:combo_id>/', views.MarcarRetiroView.as_view(), name='marcar_retiro'),
    path('reportes/', views.ReportesView.as_view(), name='reportes'),
    path('exportar/', views.ExportarExcelView.as_view(), name='exportar_excel'),
    path('estadisticas/', views.EstadisticasView.as_view(), name='estadisticas'),
    path('api/buscar-cedula/', views.BuscarCedulaAPIView.as_view(), name='api_buscar_cedula'),

    path('combos/', views.ComboListView.as_view(), name='combo_list'),
    path('combos/crear/', views.ComboCreateView.as_view(), name='combo_create'),
    path('combos/<int:pk>/editar/', views.ComboUpdateView.as_view(), name='combo_update'),
    path('combos/<int:pk>/eliminar/', views.ComboDeleteView.as_view(), name='combo_delete'),
    path('combos/<int:pk>/toggle/', views.ComboToggleView.as_view(), name='combo_toggle'),

]

"""
Context processors para la app combos.
"""
from .models import Combo


def combo_activo(request):
    """Agrega el combo activo principal al contexto de todos los templates."""
    return {
        'combo_activo': Combo.objects.filter(activo=True).order_by('nombre').first()
    }
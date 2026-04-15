"""
Models for combo retiro system.
"""
from django.db import models
from django.utils import timezone


class Combo(models.Model):
    """Represents a combo that can be assigned to a person and marked as picked up."""

    nombre = models.CharField(max_length=100, help_text="Nombre del combo")
    descripcion = models.TextField(blank=True, help_text="Descripción del contenido")

    class Meta:
        verbose_name = "Combo"
        verbose_name_plural = "Combos"
        ordering = ['nombre']

    def __str__(self) -> str:
        return self.nombre


class RegistroRetiro(models.Model):
    """Tracks the pickup of a combo by a person."""

    cedula = models.CharField(max_length=20, db_index=True, help_text="Cédula de la persona")
    nombre_completo = models.CharField(max_length=200, help_text="Nombre completo de la persona")
    telefono = models.CharField(max_length=20, blank=True, help_text="Teléfono de contacto")
    unidad_adscripcion = models.CharField(
        max_length=200,
        blank=True,
        help_text="Unidad de adscripción según API"
    )
    combo = models.ForeignKey(
        Combo,
        on_delete=models.PROTECT,
        related_name='registros',
        null=True,
        blank=True,
        help_text="Combo asignado"
    )
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del registro"
    )
    fecha_retiro = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha en que se retiró el combo"
    )
    retirado = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Indica si el combo fue retirado"
    )
    observaciones = models.TextField(
        blank=True,
        help_text="Observaciones adicionales"
    )

    class Meta:
        verbose_name = "Registro de Retiro"
        verbose_name_plural = "Registros de Retiro"
        ordering = ['-fecha_registro']
        indexes = [
            models.Index(fields=['cedula']),
            models.Index(fields=['retirado']),
            models.Index(fields=['fecha_registro']),
        ]

    def __str__(self) -> str:
        return f"{self.nombre_completo} - {self.combo.nombre}"

    def marcar_retiro(self) -> None:
        """Marks the combo as picked up with the current timestamp."""
        self.retirado = True
        self.fecha_retiro = timezone.now()
        self.save(update_fields=['retirado', 'fecha_retiro'])

    @property
    def esta_a_tiempo(self) -> bool:
        """Check if the pickup was done within expected timeframe (7 days)."""
        if not self.fecha_retiro:
            return True
        dias_transcurridos = (self.fecha_retiro - self.fecha_registro).days
        return dias_transcurridos <= 7

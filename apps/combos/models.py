"""
Models for combo retiro system - ESTRUCTURA REFACTORIZADA

Estructura de base de datos:
  - Trabajador: Datos personales (sincronizados desde mppt_2026 o manual)
  - Combo: Catálogo de combos disponibles con estado activo/inactivo
  - RegistroRetiro: Tabla pivote que registra QUÉ trabajador retiró QUÉ combo y CUÁNDO

Reglas de negocio:
  - Un trabajador puede retirar múltiples combos diferentes a lo largo del tiempo
  - Un trabajador NO puede retirar el MISMO combo más de una vez (constraint único)
  - Los datos del trabajador se sincronizan automáticamente desde la BD externa MPPT
"""
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError

class Trabajador(models.Model):
    """
    Datos del trabajador.
    Se crea/actualiza automáticamente desde la BD externa mppt_2026.
    """
    cedula = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        validators=[RegexValidator(r'^\d+$', 'La cédula debe contener solo números')],
        help_text="Cédula de identidad (única, solo números)"
    )
    nombre = models.CharField(max_length=100, help_text="Primer nombre")
    apellido = models.CharField(max_length=100, help_text="Primer apellido")
    telefono = models.CharField(
        max_length=20,
        blank=True,
        help_text="Teléfono de contacto"
    )
    email = models.EmailField(
        blank=True,
        help_text="Correo electrónico"
    )
    unidad_adscripcion = models.CharField(
        max_length=200,
        blank=True,
        help_text="Unidad organizativa de adscripción"
    )
    cargo = models.CharField(
        max_length=200,
        blank=True,
        help_text="Cargo que ocupa"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de primer registro en el sistema"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización de datos desde MPPT"
    )
    fuente = models.CharField(
        max_length=20,
        default='manual',
        choices=[
            ('mppt_db', 'Base de datos MPPT'),
            ('manual', 'Registro manual'),
        ],
        help_text="Fuente de origen de los datos"
    )

    class Meta:
        verbose_name = "Trabajador"
        verbose_name_plural = "Trabajadores"
        ordering = ['apellido', 'nombre']
        indexes = [
            models.Index(fields=['cedula']),
            models.Index(fields=['apellido', 'nombre']),
        ]

    def __str__(self) -> str:
        return f"{self.apellido}, {self.nombre} ({self.cedula})"

    @property
    def nombre_completo(self) -> str:
        """Retorna el nombre completo formateado."""
        return f"{self.nombre} {self.apellido}".strip()

    def actualizar_desde_mppt(self, datos_mppt: dict) -> bool:
        """
        Actualiza los datos del trabajador desde la BD externa MPPT.
        
        Args:
            datos_mppt: Diccionario con los datos provenientes de mppt_2026
            
        Returns:
            bool: True si hubo cambios, False si los datos ya estaban actualizados
        """
        cambios = False
        campos_mapeo = {
            'nombre': 'nombre',
            'apellido': 'apellido',
            'telefono': 'telefono',
            'email': 'email',
            'unidad_adscripcion': 'unidad_adscripcion',
            'cargo': 'cargo',
        }
        
        for campo_modelo, clave_mppt in campos_mapeo.items():
            valor_nuevo = (datos_mppt.get(clave_mppt) or '').strip()
            valor_actual = getattr(self, campo_modelo)
            if valor_nuevo and valor_actual != valor_nuevo:
                setattr(self, campo_modelo, valor_nuevo)
                cambios = True
        
        if cambios:
            self.fuente = 'mppt_db'
            self.save(update_fields=list(campos_mapeo.keys()) + ['fuente', 'fecha_actualizacion'])
        return cambios


class Combo(models.Model):
    """
    Catálogo de combos disponibles para retiro.
    REGLA: Solo 1 combo puede estar activo a la vez en todo el sistema.
    """
    nombre = models.CharField(
        max_length=100,
        unique=True,
        help_text="Nombre único del combo"
    )
    descripcion = models.TextField(
        blank=True,
        help_text="Descripción del contenido del combo"
    )
    activo = models.BooleanField(
        default=True,
        db_index=True,
        help_text="¿Está disponible para asignar?"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Combo"
        verbose_name_plural = "Combos"
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['activo', 'nombre']),
        ]

    def __str__(self) -> str:
        status = "✅" if self.activo else "❌"
        return f"{status} {self.nombre}"

    def tiene_retiros(self) -> bool:
        """Verifica si el combo tiene registros de retiro asociados."""
        return self.registros.exists()

    @property
    def total_retiros(self) -> int:
        """Retorna la cantidad total de veces que se ha retirado este combo."""
        return self.registros.count()

    def clean(self):
        """Validación adicional para formularios Django."""
        if self.activo:
            otros_activos = Combo.objects.filter(activo=True).exclude(pk=self.pk).count()
            if otros_activos > 0:
                pass  # El save() se encargará de desactivar los otros

    def save(self, *args, **kwargs):
        """
        Sobrescribe save() para garantizar que solo 1 combo esté activo.
        Si este combo se activa, desactiva automáticamente todos los demás.
        """
        self.full_clean()
        if self.activo:
            Combo.objects.exclude(pk=self.pk).update(activo=False)
        super().save(*args, **kwargs)

    @classmethod
    def activar_unico(cls, combo_id):
        """
        Método de clase para activar un combo y desactivar el resto.
        Útil para vistas o scripts externos.
        """
        combo = cls.objects.get(pk=combo_id)
        combo.activo = True
        combo.save()
        return combo


class RegistroRetiro(models.Model):
    """
    Tabla pivote: registra el retiro de un combo por un trabajador.
    
    Reglas de negocio:
    - Un trabajador puede retirar múltiples combos diferentes a lo largo del tiempo
    - Un trabajador NO puede retirar el MISMO combo más de una vez (validado por constraint)
    - Cada registro incluye timestamp exacto para auditoría y reportes
    """
    trabajador = models.ForeignKey(
        Trabajador,
        on_delete=models.PROTECT,
        related_name='registros_retiro',
        help_text="Trabajador que retiró el combo"
    )
    combo = models.ForeignKey(
        Combo,
        on_delete=models.PROTECT,
        related_name='registros',
        help_text="Combo que fue retirado"
    )
    fecha_retiro = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Fecha y hora exacta del retiro"
    )
    observaciones = models.TextField(
        blank=True,
        help_text="Observaciones adicionales del operador"
    )
    operador = models.CharField(
        max_length=100,
        blank=True,
        help_text="Usuario/operador que registró el retiro"
    )

    class Meta:
        verbose_name = "Registro de Retiro"
        verbose_name_plural = "Registros de Retiro"
        ordering = ['-fecha_retiro']
        # ✅ Constraint: Un trabajador NO puede retirar el mismo combo 2 veces
        constraints = [
            models.UniqueConstraint(
                fields=['trabajador', 'combo'],
                name='unico_retiro_por_trabajador_combo'
            ),
        ]
        indexes = [
            models.Index(fields=['trabajador', 'combo']),
            models.Index(fields=['fecha_retiro']),
            models.Index(fields=['combo', 'fecha_retiro']),
            models.Index(fields=['trabajador', 'fecha_retiro']),
        ]

    def __str__(self) -> str:
        return f"{self.trabajador.nombre_completo} → {self.combo.nombre} ({self.fecha_retiro:%d/%m/%Y %H:%M})"

    @classmethod
    def ya_retiro_combo(cls, trabajador_id: int, combo_id: int) -> bool:
        """
        Verifica si un trabajador ya retiró un combo específico.
        
        Args:
            trabajador_id: ID del trabajador
            combo_id: ID del combo
            
        Returns:
            bool: True si ya existe un registro, False en caso contrario
        """
        return cls.objects.filter(trabajador_id=trabajador_id, combo_id=combo_id).exists()

    @classmethod
    def obtener_historico_trabajador(cls, trabajador_id: int):
        """
        Obtiene el histórico completo de retiros de un trabajador.
        
        Args:
            trabajador_id: ID del trabajador
            
        Returns:
            QuerySet de RegistroRetiro ordenado por fecha descendente
        """
        return cls.objects.filter(
            trabajador_id=trabajador_id
        ).select_related('combo').order_by('-fecha_retiro')
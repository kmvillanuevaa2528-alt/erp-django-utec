# ventas/models.py
"""Modelos de la app ventas — Espiral 2 W05.

Modelos implementados:
    Venta        — encabezado de una venta interna.
    DetalleVenta — línea de producto dentro de una venta.
    Pedido       — orden de compra del canal e-commerce (Espiral 5).

Decisiones de diseño aplicadas:
    D-03: Venta.cliente  → PROTECT.
    D-04: Venta.total    → @property calculada, no campo de BD.
    D-05: DetalleVenta.producto → PROTECT.
    D-06: DetalleVenta.precio_unitario → almacenado (histórico).
"""
from decimal import Decimal
from django.core.validators import MinValueValidator
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from clientes.models import Cliente
from productos.models import Producto


# ── Venta ─────────────────────────────────────────────────────────────────

class Venta(models.Model):
    """Registro de una compra de peluches o artículos de regalo realizada en KENI Peluches.

    El total no se almacena en la BD (D-04); se calcula
    sumando los subtotales de cada DetalleVenta asociado.
    """

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,      # D-03: no borrar cliente con ventas
        related_name='ventas',
        verbose_name='Cliente'
    )
    fecha   = models.DateTimeField(
        auto_now_add=True, verbose_name='Fecha de compra'
    )

    class Meta:
        verbose_name        = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering            = ['-fecha']

    def __str__(self) -> str:
        return f"Venta #{self.pk} — {self.cliente} ({self.fecha:%d/%m/%Y})"

    @property
    def total(self) -> Decimal:
        """Total de la venta: suma de subtotales de cada línea.

        Decisión D-04: no se almacena en BD para cumplir 3FN.
        Para dashboards con muchos registros, usar:
            Venta.objects.annotate(total=Sum(...))

        Returns:
            Decimal: suma de (cantidad × precio_unitario) por línea.
        """
        return sum(
            (d.subtotal for d in self.detalles.all()),
            Decimal('0.00')        # valor inicial para venta sin detalles
        )


# ── DetalleVenta ───────────────────────────────────────────────────────────

class DetalleVenta(models.Model):
    """Peluche o artículo incluido en una venta.

    precio_unitario conserva el precio histórico del producto (D-06).
    """

    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name='detalles',
        verbose_name='Venta'
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='detalles_venta',
        verbose_name='Producto'
    )
    cantidad = models.PositiveIntegerField(
        verbose_name='Cantidad'
    )
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Precio unitario del peluche',
        help_text='Precio al momento de la venta (D-06).'
    )

    class Meta:
        verbose_name = 'Detalle de venta'
        verbose_name_plural = 'Detalles de venta'

    def clean(self) -> None:
        super().clean()

        if self.cantidad is not None and self.cantidad < 1:
            raise ValidationError({
                'cantidad': 'La cantidad debe ser al menos 1.'
            })

    def __str__(self) -> str:
        return f"{self.producto.nombre} × {self.cantidad}"

    @property
    def subtotal(self) -> Decimal:
        """Subtotal de la línea: cantidad × precio unitario."""
        return self.precio_unitario * self.cantidad

    def save(self, *args, **kwargs) -> None:
        """Captura el precio actual si no se especificó."""
        if self.precio_unitario is None:
            self.precio_unitario = self.producto.precio

        super().save(*args, **kwargs)

        


# ── Pedido ─────────────────────────────────────────────────────────────────

class Pedido(models.Model):
    """Orden de compra del canal e-commerce.

    Nota: se implementa en la Espiral 5 (W13–W15).
    Se define aquí para completar el esquema ER aprobado.
    """

    ESTADO_CHOICES = [
        ('pendiente',  'Pendiente de pago'),
        ('pagado',     'Pago confirmado'),
        ('enviado',    'En camino al cliente'),
        ('entregado',  'Entregado al cliente'),
        ('cancelado',  'Cancelado'),
    ]

    numero_pedido = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Folio del pedido',
        help_text='Folio único para identificar el pedido de peluches. Se conserva el formato actual del sistema.'
    )
    cliente       = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='pedidos',
        verbose_name='Cliente'
    )
    estado        = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name='Estado'
    )
    fecha_pedido  = models.DateTimeField(
        auto_now_add=True, verbose_name='Fecha en que se realizó el pedido'
    )
    fecha_entrega = models.DateField(
        null=True, blank=True, verbose_name='Fecha estimada o acordada de entrega'
    )
    # En la clase Pedido, reemplazar el campo total_pagado:

    total_pagado  = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],  # ← agregar
        verbose_name='Importe pagado por el pedido'
    )
    # ventas/models.py — en la clase Pedido, agregar después de total_pagado:

    items_snapshot = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Detalle de peluches solicitados',
        help_text=(
            'Copia de los peluches y artículos seleccionados al crear el pedido. '
            'Estructura: [{"producto_id": 1, "nombre": "...", '
            '"cantidad": 2, "precio": "500.00"}]'
        )
    )
    # ventas/models.py — en Pedido, después de items_snapshot:

    correo_enviado = models.BooleanField(
        default=False,
        verbose_name='Correo de confirmación enviado',
        help_text='True cuando se envió el correo de confirmación al cliente.'
    )

    class Meta:
        verbose_name        = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering            = ['-fecha_pedido']

    def __str__(self) -> str:
        return f"{self.numero_pedido} — {self.cliente} [{self.get_estado_display()}]"

    def clean(self) -> None:
        """Valida que la fecha de entrega no sea anterior al pedido.

        Raises:
            ValidationError: si fecha_entrega < fecha_pedido.date().
        """
        super().clean()

        if (
            self.fecha_entrega
            and self.fecha_pedido
            and self.fecha_entrega < self.fecha_pedido.date()
        ):
            raise ValidationError({
                'fecha_entrega': (
                    'La fecha de entrega no puede ser anterior '
                    'a la fecha del pedido.'
                )
            })
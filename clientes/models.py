# clientes/models.py
"""Modelos de la app clientes — Espiral 2 W05."""
from django.db import models


class Cliente(models.Model):
    """Representa a una persona que compra peluches o artículos de regalo en KENI Peluches.

    Atributos:
        nombre:   Nombre completo o razón social.
        correo:   Correo electrónico único (identificador principal).
        telefono: Teléfono de contacto (opcional).
        activo:   Soft-delete: False = dado de baja sin borrar historial.
        creado:   Fecha de registro (automática, inmutable).
    """

    nombre   = models.CharField(
        max_length=150, verbose_name='Nombre del cliente'
    )
    correo   = models.EmailField(
        unique=True, verbose_name='Correo electrónico'
    )
    telefono = models.CharField(
        max_length=20, blank=True, verbose_name='Teléfono'
    )
    activo   = models.BooleanField(
        default=True, verbose_name='Cliente activo'
    )
    creado   = models.DateTimeField(
        auto_now_add=True, verbose_name='Fecha de alta del cliente'
    )

    class Meta:
        verbose_name        = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering            = ['nombre']

    def __str__(self) -> str:
        return self.nombre
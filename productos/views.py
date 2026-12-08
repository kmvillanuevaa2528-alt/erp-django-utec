# productos/views.py
"""Vistas de la app productos — versión final (W07 + W08 + W09 + W11).

W07: ListView y DetailView con select_related y paginación.
W08: Create / Update / Delete con LoginRequiredMixin y mensajes flash.
W09: ProductoDeleteView exige el permiso 'productos.delete_producto'.
"""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView
)

from .forms import ProductoForm
from .models import Producto

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import Producto


@login_required
def exportar_excel(request):
    """Genera y descarga un libro de Excel (.xlsx) con el catálogo de productos."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Inventario ERP"

    # Encabezados
    headers = ["ID", "Nombre", "Categoría", "Proveedor", "Precio ($)", "Stock", "Estado"]
    ws.append(headers)

    # Aplicar estilos de encabezado (AzulERP)
    header_font = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="0A2342", end_color="0A2342", fill_type="solid")
    
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # Filas de datos
    productos = Producto.objects.select_related('categoria', 'proveedor').all()
    for p in productos:
        ws.append([
            p.pk,
            p.nombre,
            p.categoria.nombre if p.categoria else "Sin categoría",
            p.proveedor.nombre if p.proveedor else "Sin proveedor",
            float(p.precio),
            p.stock,
            "Activo" if p.activo else "Inactivo"
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response['Content-Disposition'] = 'attachment; filename="inventario_productos.xlsx"'
    wb.save(response)
    return response

# ── W07: lectura ─────────────────────────────────────────────────────────────

class ProductoListView(ListView):
    """Lista paginada de productos activos."""

    model               = Producto
    template_name       = 'productos/lista.html'
    context_object_name = 'productos'
    paginate_by         = 20

    def get_queryset(self):
        """Devuelve productos activos con FKs pre-cargadas (evita N+1)."""
        return (
            Producto.objects
            .select_related('categoria', 'proveedor')
            .filter(activo=True)
            .order_by('nombre')
        )


class ProductoDetailView(DetailView):
    """Vista de detalle de un producto individual."""

    model               = Producto
    template_name       = 'productos/detalle.html'
    context_object_name = 'producto'
    pk_url_kwarg        = 'producto_id'

    def get_queryset(self):
        """Pre-carga FKs para evitar queries adicionales en el template."""
        return Producto.objects.select_related('categoria', 'proveedor')


# ── W08: escritura ───────────────────────────────────────────────────────────

class ProductoCreateView(LoginRequiredMixin, CreateView):
    """Formulario para crear un nuevo producto.

    Redirige a /accounts/login/ si el usuario no está autenticado.
    """

    model         = Producto
    form_class    = ProductoForm
    template_name = 'productos/crear.html'
    success_url   = reverse_lazy('productos:lista')

    def form_valid(self, form):
        """Agrega mensaje flash de éxito al guardar."""
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Producto "{self.object.nombre}" creado exitosamente.'
        )
        return response


class ProductoUpdateView(LoginRequiredMixin, UpdateView):
    """Formulario para editar un producto existente."""

    model         = Producto
    form_class    = ProductoForm
    template_name = 'productos/editar.html'
    pk_url_kwarg  = 'producto_id'
    success_url   = reverse_lazy('productos:lista')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Producto "{self.object.nombre}" actualizado.'
        )
        return response


# ── W09: borrado con permiso ─────────────────────────────────────────────────

class ProductoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Confirmación y borrado de un producto.

    Requiere permiso 'productos.delete_producto'.
    Sin login: redirige al login. Con login pero sin permiso: HTTP 403.
    """

    model               = Producto
    template_name       = 'productos/eliminar.html'
    pk_url_kwarg        = 'producto_id'
    success_url         = reverse_lazy('productos:lista')
    permission_required = 'productos.delete_producto'
    raise_exception     = True

    def handle_no_permission(self):
        """Sin login → redirige al login. Con login pero sin permiso → 403."""
        if not self.request.user.is_authenticated:
            return redirect_to_login(self.request.get_full_path())
        raise PermissionDenied

    def form_valid(self, form):
        nombre   = self.object.nombre
        response = super().form_valid(form)
        messages.success(self.request, f'Producto "{nombre}" eliminado.')
        return response
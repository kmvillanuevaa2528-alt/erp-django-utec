from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    help = 'Crea los 3 grupos base: Gerente, Vendedor y Almacén'
    def handle(self, *args, **options):
        roles = {
            'Gerente': ['add_producto','change_producto','delete_producto','view_producto','add_cliente','change_cliente','delete_cliente','view_cliente','add_venta','change_venta','delete_venta','view_venta'],
            'Vendedor': ['view_producto','add_cliente','change_cliente','view_cliente','add_venta','view_venta'],
            'Almacén': ['add_producto','change_producto','view_producto','add_proveedor','change_proveedor','view_proveedor']
        }
        for nombre, perms in roles.items():
            g, _ = Group.objects.get_or_create(name=nombre)
            g.permissions.set(Permission.objects.filter(codename__in=perms))
        self.stdout.write(self.style.SUCCESS('Grupos creados'))

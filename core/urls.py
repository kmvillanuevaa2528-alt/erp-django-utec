# core/urls.py — agregar las rutas de API y token
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.authtoken.views import obtain_auth_token
from . import views

# Importar y combinar todas las URLs de la API
from productos.api_urls   import urlpatterns as productos_api
from clientes.api_urls    import urlpatterns as clientes_api
from proveedores.api_urls import urlpatterns as proveedores_api
from ventas.api_urls      import urlpatterns as ventas_api

api_urlpatterns = (
    productos_api +
    clientes_api  +
    proveedores_api +
    ventas_api
)

urlpatterns = [
    path('admin/',      admin.site.urls),
    path('',            views.bienvenida,             name='inicio'),
    path('accounts/',   include('allauth.urls')),
    # API REST
    path('api/',        include((api_urlpatterns, 'api'))),
    path('api/auth/token/', obtain_auth_token, name='api_token'),
    # Apps del ERP (interfaz web)
    path('clientes/',    include('clientes.urls',    namespace='clientes')),
    path('proveedores/', include('proveedores.urls', namespace='proveedores')),
    path('productos/',   include('productos.urls',   namespace='productos')),
    path('ventas/',      include('ventas.urls',       namespace='ventas')),
    path('catalogo/', include('catalogo.urls', namespace='catalogo')),
    path('reportes/',    include('reportes.urls',     namespace='reportes')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Archivos estáticos: habilitar para pruebas locales con DEBUG=False.
if settings.DEBUG is False:
    from django.views.static import serve

    urlpatterns += [
        path(
            'static/<path:path>',
            serve,
            {
                'document_root': str(settings.STATICFILES_DIRS[0]),
            },
        ),
    ]

from django.conf import settings
from django.urls import re_path
from django.views.static import serve

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
from django.urls import re_path
from django.views.static import serve
from django.conf import settings

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]


# Ruta temporal para probar el reporte diario
urlpatterns += [
    path(
        'prueba-reporte-ventas/',
        views.probar_reporte_ventas,
        name='probar_reporte_ventas',
    ),
]

# Endpoint protegido para el reporte diario automático
urlpatterns += [
    path(
        'api/interno/reporte-diario/',
        views.ejecutar_reporte_diario,
        name='ejecutar_reporte_diario',
    ),
]


# Cron externo: reporte diario
from django.urls import path as _path
from ventas.views import cron_reporte_diario as _cron_reporte_diario
urlpatterns += [_path('cron/reporte-diario/', _cron_reporte_diario)]

from ventas.views import cron_reporte_programado as _cron_reporte_programado
urlpatterns += [_path('cron/reporte-programado/', _cron_reporte_programado)]

# Endpoint protegido para el resumen diario de inventario
urlpatterns += [
    path(
        'api/interno/resumen-stock-diario/',
        views.ejecutar_resumen_stock_diario,
        name='ejecutar_resumen_stock_diario',
    ),
]

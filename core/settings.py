# core/settings.py — verificar que existe al inicio:
from datetime import datetime, timedelta   # ← agregar si no está

# (ya debería estar si se instaló dj-database-url en W03)

# core/settings.py  (guardar como UTF-8)
import environ
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Variables de entorno ──────────────────────────────────────────────────
env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env(
    'SECRET_KEY',
    default='dev-clave-segura-para-desarrollo-w01'
)

DEBUG = env.bool('DEBUG', default=True)

ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    'testserver',
    'django-w4le.onrender.com',
]

# Necesario para login/formularios por HTTPS en Render
CSRF_TRUSTED_ORIGINS = ['https://django-w4le.onrender.com']

# core/settings.py — actualizar INSTALLED_APPS:
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    # Terceros
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'rest_framework',
    'rest_framework.authtoken',
    'django_filters',              # ← nuevo (nombre de app es django_filters)
    'whitenoise.runserver_nostatic',
    # Apps del ERP
    'core',
    'clientes',
    'proveedores',
    'productos',
    'ventas',
    'reportes',
    'configuracion',
    'catalogo',                    # ← nuevo
# core/settings.py — en INSTALLED_APPS, después de rest_framework:
    'anymail',    # ← agregar
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'core.urls'

# core/settings.py — actualizar TEMPLATES[0]['OPTIONS']['context_processors']:
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Context processor del carrito — W13
                'catalogo.context_processors.carrito_info',
            ],
        },
    },
]

# ── Base de datos ─────────────────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        'OPTIONS': {'timeout': 20},
    }
}

# ── Internacionalización ──────────────────────────────────────────────────
LANGUAGE_CODE = 'es-mx'
TIME_ZONE     = 'America/Mexico_City'
USE_I18N      = True
USE_TZ        = True

# ── Archivos estáticos y media ────────────────────────────────────────────
STATIC_URL       = '/static/'
STATIC_ROOT      = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL  = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# ── Autenticación ─────────────────────────────────────────────────────────
LOGIN_URL           = '/accounts/login/'
LOGIN_REDIRECT_URL  = '/productos/'
LOGOUT_REDIRECT_URL = '/'

SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

ACCOUNT_LOGIN_METHODS      = {'username'}
ACCOUNT_EMAIL_REQUIRED     = False
ACCOUNT_EMAIL_VERIFICATION = 'none'
ACCOUNT_LOGOUT_ON_GET = False
ACCOUNT_SESSION_REMEMBER   = True

# ── DRF ───────────────────────────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ── JAZZMIN — admin temático comida china ─────────────────────────────────
JAZZMIN_SETTINGS = {
    # Identidad
    'site_title':    'KENI Peluches',
    'site_header':   'KENI Peluches',
    'site_brand':    'KENI ♡ Peluches',
    'welcome_sign':  'Bienvenida a KENI Peluches · Un mundo de ternura',
    "copyright": "KENI Peluches - Kenia Marisol Villanueva Araiza",
    'site_icon':     None,
    'site_logo':     None,

    # Búsqueda global
    'search_model':  ['clientes.Cliente', 'productos.Producto'],

    # Menú superior
    'topmenu_links': [
        {'name': 'Inicio ERP', 'url': '/', 'new_window': False},
        {'name': 'Productos',  'url': '/productos/'},
        {'name': 'Clientes',   'url': '/clientes/'},
        {'name': 'Ventas',     'url': '/ventas/'},
    ],

    'usermenu_links': [
        {'name': 'Ver ERP', 'url': '/', 'new_window': False},
    ],

    # Orden del menú lateral
    'order_with_respect_to': [
        'clientes', 'proveedores', 'productos',
        'ventas', 'configuracion', 'auth',
    ],

    # Iconos Font Awesome
    'icons': {
        'auth':                           'fas fa-users-cog',
        'auth.user':                      'fas fa-user',
        'auth.Group':                     'fas fa-users',
        'clientes.Cliente':               'fas fa-users',
        'proveedores.Proveedor':          'fas fa-truck',
        'productos.Categoria':            'fas fa-tags',
        'productos.Producto':             'fas fa-utensils',
        'ventas.Venta':                   'fas fa-receipt',
        'ventas.DetalleVenta':            'fas fa-list',
        'ventas.Pedido':                  'fas fa-bell-concierge',
        'configuracion.ConfiguracionERP': 'fas fa-cogs',
    },
    'default_icon_parents':  'fas fa-folder',
    'default_icon_children': 'fas fa-circle',

    # Apariencia
    'related_modal_active': True,
    'custom_css':               'erp_custom.css',  
    'hide_apps':  [],
    'show_sidebar':         True,
    'navigation_expanded':  True,
    'show_ui_builder':      False,

    # Ocultar del menú lo que no se usa (siguen existiendo por URL)
    'hide_models': [],

    'changeform_format': 'horizontal_tabs',
    'language_chooser':  False,
}

# core/settings.py — configuración de correo electrónico

# ── CORREO ELECTRÓNICO ────────────────────────────────────────────────────
# En desarrollo: usar el backend de consola (imprime en terminal)
# En producción: anymail con SendGrid
EMAIL_BACKEND = env(
    'EMAIL_BACKEND',
    default='anymail.backends.sendgrid.EmailBackend'
)

# Dirección del remitente visible en los correos
DEFAULT_FROM_EMAIL = env(
    'DEFAULT_FROM_EMAIL',
    default='ERP Django <noreply@erp-django.com>'
)

# Nombre del asunto con prefijo del sistema
EMAIL_SUBJECT_PREFIX = '[ERP Django] '

# Administradores que reciben alertas del sistema
ADMINS = [
    ('Admin ERP', env('ADMIN_EMAIL', default='admin@erp-django.com')),
]

# Destinatario fijo opcional para las confirmaciones de pedidos.
# Si queda vacío, se usa el correo del cliente.
PEDIDOS_EMAIL_DESTINO = env('PEDIDOS_EMAIL_DESTINO', default='').strip()

# Configuración de django-anymail (SendGrid)
SENDGRID_API_KEY = env('SENDGRID_API_KEY', default='').strip()
ANYMAIL = {
    'SENDGRID_API_KEY': SENDGRID_API_KEY,
}

# core/settings.py — agregar al final (antes de JAZZMIN_SETTINGS):

# ── STRIPE (Pasarela de pago) ──────────────────────────────────────────────
STRIPE_SECRET_KEY     = env('STRIPE_SECRET_KEY',     default='sk_test_placeholder')
STRIPE_PUBLISHABLE_KEY = env('STRIPE_PUBLISHABLE_KEY', default='pk_test_placeholder')
STRIPE_WEBHOOK_SECRET = env('STRIPE_WEBHOOK_SECRET', default='whsec_placeholder')

JAZZMIN_UI_TWEAKS = {
    'navbar_small_text':         False,
    'footer_small_text':         False,
    'body_small_text':           False,
    'brand_small_text':          False,
    'brand_colour':              'navbar-pink',
    'accent':                    'accent-light',
    'navbar':                    'navbar-pink',
    'no_navbar_border':          False,
    'navbar_fixed':              True,
    'layout_boxed':              False,
    'footer_fixed':              False,
    'sidebar_fixed':             True,
    'sidebar':                   'sidebar-dark',
    'sidebar_nav_small_text':    False,
    'sidebar_disable_expand':    False,
    'sidebar_nav_child_indent':  True,
    'sidebar_nav_compact_style': False,
    'sidebar_nav_legacy_style':  False,
    'sidebar_nav_flat_style':    False,
    'theme':                     'flatly',
    'default_theme_mode':        'auto',
    'button_classes': {
        'primary':   'btn-primary',
        'secondary': 'btn-secondary',
        'info':      'btn-info',
        'warning':   'btn-warning',
        'danger':    'btn-danger',
        'success':   'btn-success',
    },
}

# ── Logging ───────────────────────────────────────────────────────────────
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "loggers": {
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}

# ── STRIPE (Pasarela de pago) ──────────────────────────────────────────────
STRIPE_SECRET_KEY      = env('STRIPE_SECRET_KEY',      default='sk_test_placeholder')
STRIPE_PUBLISHABLE_KEY = env('STRIPE_PUBLISHABLE_KEY', default='pk_test_placeholder')
STRIPE_WEBHOOK_SECRET  = env('STRIPE_WEBHOOK_SECRET',  default='whsec_placeholder')

# core/settings.py — agregar al final (después de JAZZMIN_SETTINGS):

# ── CELERY — Cola de tareas asíncronas ────────────────────────────────────
# Broker: Redis almacena los mensajes de las tareas pendientes
CELERY_BROKER_URL = env('REDIS_URL', default='redis://localhost:6379/0')

# Backend: Redis almacena los resultados de las tareas (opcional)
CELERY_RESULT_BACKEND = env('REDIS_URL', default='redis://localhost:6379/0')

# Formato de serialización (JSON es seguro y portable)
CELERY_ACCEPT_CONTENT    = ['json']
CELERY_TASK_SERIALIZER   = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# Zona horaria (heredar de Django)
CELERY_TIMEZONE = TIME_ZONE   # 'America/Mexico_City'

# Reintentos automáticos ante fallos de conexión al broker
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# Tiempo máximo que puede correr una tarea antes de ser terminada (segundos)
CELERY_TASK_SOFT_TIME_LIMIT = 300   # 5 minutos
CELERY_TASK_TIME_LIMIT       = 360  # 6 minutos (hard limit)

# Prefijo para las colas (útil si se comparte Redis entre proyectos)
CELERY_TASK_DEFAULT_QUEUE = 'erp_django'

# Para tests: ejecutar tareas sincrónicamente (sin worker)
# Se activa en tests con @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
CELERY_TASK_ALWAYS_EAGER         = False
CELERY_TASK_EAGER_PROPAGATES     = True

import sys
TESTING = 'test' in sys.argv

if TESTING:
    CELERY_TASK_ALWAYS_EAGER = True
    CELERY_TASK_EAGER_PROPAGATES = True
    CELERY_BROKER_URL = 'memory://'

    # core/settings.py — agregar después de CELERY_TASK_ALWAYS_EAGER:

# ── CELERY BEAT — Tareas programadas ──────────────────────────────────────
from celery.schedules import crontab

# Hora configurable para el resumen diario de inventario
ALERTA_STOCK_HORA = env('ALERTA_STOCK_HORA', default='08:00')

try:
    _hora_stock = datetime.strptime(ALERTA_STOCK_HORA, '%H:%M')
except ValueError:
    raise ValueError(
        "ALERTA_STOCK_HORA debe tener el formato HH:MM, por ejemplo 08:00"
    )

CELERY_BEAT_SCHEDULE = {

    # Verificar stock bajo cada hora
    'verificar-stock-bajo-cada-hora': {
        'task':     'ventas.verificar_stock_bajo',
        'schedule': timedelta(hours=1),
        'args':     (5,),   # umbral = 5 unidades
        'options':  {'queue': 'erp_django'},
    },

    # Reporte de ventas diario a las 8:00 AM (hora México)
    'reporte-ventas-diario-8am': {
        'task':     'ventas.reporte_ventas_diario',
        'schedule': crontab(hour=8, minute=0),
        'options':  {'queue': 'erp_django'},
    },

    # Resumen diario de inventario
    'resumen-stock-diario': {
        'task': 'ventas.resumen_stock_diario',
        'schedule': crontab(hour=_hora_stock.hour, minute=_hora_stock.minute),
        'options': {'queue': 'erp_django'},
    },
}# Necesario para que Beat use la zona horaria de Django (no UTC)
CELERY_BEAT_TIMEZONE = TIME_ZONE   # 'America/Mexico_City'

# Dominio p?blico utilizado en enlaces de correo.
SITE_URL = env('SITE_URL', default='https://erp-django-utec-ib9f.onrender.com')

# Clave privada para activar el reporte diario desde GitHub Actions
REPORTE_DIARIO_TOKEN = env('REPORTE_DIARIO_TOKEN', default='').strip()


# Token para disparar el reporte diario desde GitHub Actions
import os as _os
CRON_TOKEN = _os.environ.get('CRON_TOKEN', '')

REPORTE_DIARIO_HORA = _os.environ.get('REPORTE_DIARIO_HORA', '08:00')

# Identidad comercial de la instalación
NOMBRE_EMPRESA = 'KENI Peluches'
PROPIETARIA_EMPRESA = 'Kenia Marisol Villanueva Araiza'

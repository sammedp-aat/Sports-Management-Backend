# ============================================================
#  config/wsgi.py
#
#  WSGI entrypoint. Point Gunicorn (production) or the Django
#  dev server at this module:
#
#      gunicorn config.wsgi:application
# ============================================================

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

application = get_wsgi_application()
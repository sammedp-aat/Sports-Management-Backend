# ============================================================
#  config/asgi.py
#
#  ASGI entrypoint. Point your ASGI server (e.g. uvicorn/daphne)
#  at this module:
#
#      uvicorn config.asgi:application
#
#  [FUTURE] Enables WebSocket support and async views when needed.
# ============================================================

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

application = get_asgi_application()
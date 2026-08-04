# ============================================================
#  config/urls.py
#
#  Root URL configuration. Currently exposes only the Django
#  admin and the OpenAPI schema (Swagger UI) — no domain APIs
#  yet. Application routers will be wired in under the /api/
#  namespace as their endpoints are implemented.
# ============================================================

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    # Django admin.
    path("admin/", admin.site.urls),
    # Versioned API. URL path versioning keeps v1/v2 upgrades clean.
    path("api/v1/auth/", include("apps.users.urls")),
    # OpenAPI schema (machine-readable).
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Interactive docs.
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]

# ------------------------------------------------------------------
# [FUTURE] Wire remaining application routers here as features are
#   added, e.g.:
#       path("api/v1/teams/", include("apps.teams.urls")),
#       path("api/v1/players/", include("apps.players.urls")),
#       path("api/v1/matches/", include("apps.matches.urls")),
# ------------------------------------------------------------------

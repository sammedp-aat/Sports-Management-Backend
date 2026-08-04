# ============================================================
#  URL routing for users.
#
#  Mounted under ``api/v1/auth/`` in the root ``config/urls.py``.
#  API versioning is handled by DRF's URLPathVersioning.
# ============================================================

from django.urls import path

from apps.users.views import LoginAPIView, RegisterAPIView

app_name = "users"

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("login/", LoginAPIView.as_view(), name="login"),
]

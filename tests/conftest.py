# ============================================================
#  Pytest shared fixtures (project-wide).
#
#  pytest-django is configured in pyproject.toml via
#  DJANGO_SETTINGS_MODULE = config.settings.test.
#
#  [FUTURE] Add reusable fixtures here, e.g.:
#      @pytest.fixture
#      def api_client():
#          from rest_framework.test import APIClient
#          return APIClient()
# ============================================================

import pytest


@pytest.fixture
def db_ready(django_db_setup, django_db_blocker):
    """Explicit marker that the test database is available.

    Provided so tests can rely on the Django test database without
    repeating django_db_setup boilerplate in every module.
    """
    with django_db_blocker.unblock():
        yield

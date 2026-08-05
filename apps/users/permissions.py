# ============================================================
#  Custom DRF permissions for users.
#
#  Role-based authorization foundation. The three canonical roles
#  (admin / coach / player) are stored on ``User.role`` and seeded
#  by a data migration. Composed permissions (e.g. staff_or_coach)
#  can be built from these primitives as the domain grows.
# ============================================================

from rest_framework.permissions import BasePermission

from apps.users.models import Role


class HasRole(BasePermission):
    """Allow access only to authenticated users holding a given role.

    Subclass and set ``allowed_roles`` (a tuple of ``Role.Kind``
    codenames) to build a specific role permission.
    """

    allowed_roles: tuple = ()

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user.is_authenticated
            and getattr(user, "role", None) is not None
            and user.role.codename in self.allowed_roles
        )


class IsAdminRole(HasRole):
    """Allow only users with the admin role."""

    allowed_roles = (Role.Kind.ADMIN,)


class IsCoachRole(HasRole):
    """Allow only users with the coach role."""

    allowed_roles = (Role.Kind.COACH,)


class IsPlayerRole(HasRole):
    """Allow only users with the player role."""

    allowed_roles = (Role.Kind.PLAYER,)


class IsAdminOrCoachRole(HasRole):
    """Allow only users with the admin or coach role."""

    allowed_roles = (Role.Kind.ADMIN, Role.Kind.COACH)

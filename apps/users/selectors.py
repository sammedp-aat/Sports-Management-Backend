# ============================================================
#  Selectors (read side) for users.
#
#  Encapsulate all read queries so views and serializers stay
#  thin and queries stay reusable and testable in isolation.
#  Selectors never mutate state.
# ============================================================

from apps.users.models import User


def user_exists_by_email(*, email: str) -> bool:
    """Return ``True`` if a user with the given email already exists.

    The lookup is case-insensitive so that ``Sam@Example.com`` and
    ``sam@example.com`` are treated as the same account.

    Args:
        email: The email address to check.

    Returns:
        ``True`` if at least one user has that email, else ``False``.

    """
    return User.objects.filter(email__iexact=email).exists()


def get_user_by_email(*, email: str) -> User | None:
    """Return the user matching the email, or ``None`` if not found.

    The lookup is case-insensitive, consistent with
    ``user_exists_by_email``.

    Args:
        email: The email address to look up.

    Returns:
        The matching user instance, or ``None`` if no user exists.

    """
    try:
        return User.objects.get(email__iexact=email)
    except User.DoesNotExist:
        return None

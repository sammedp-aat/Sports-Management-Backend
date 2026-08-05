# ============================================================
#  Stateless token generators for the auth flows.
#
#  Both generators derive their HMAC hash from user attributes via
#  Django's ``PasswordResetTokenGenerator``, so no database storage
#  is needed and tokens self-invalidate when the relevant state
#  changes (password, verification flag).
# ============================================================

from django.contrib.auth.tokens import PasswordResetTokenGenerator


# Django's default generator is used for password reset. Its hash value
# includes the user's password hash and last_login, so a token can never
# be replayed after the password has been changed (or the user logs in
# again) — i.e. every reset token is effectively single-use.
default_reset_token_generator = PasswordResetTokenGenerator()


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Single-use token generator for email verification.

    The hash value embeds ``email_verified``, so the token stops
    validating the moment the email is marked verified — old tokens
    cannot be replayed against a verified account.
    """

    def _make_hash_value(self, user, timestamp: int) -> str:
        """Combine the user's identity and verification state into a hash."""
        return f"{user.pk}{user.email}{user.email_verified}{timestamp}"


email_verification_token_generator = EmailVerificationTokenGenerator()

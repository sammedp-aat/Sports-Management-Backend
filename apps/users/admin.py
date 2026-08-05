# ============================================================
#  Django admin registrations for users.
#
#  The custom User model is email-only (username is None), so the
#  admin needs an email-first UserAdmin plus custom forms. Django's
#  stock UserCreationForm hardcodes a `username` field, and its
#  UserChangeForm injects a phantom `username` field through the
#  `field_classes` Meta option — both must be replaced.
# ============================================================

from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import UserChangeForm

from apps.users.models import Role, User


class UserAdminCreationForm(forms.ModelForm):
    """Form used to create users from the admin (email + password)."""

    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Password confirmation",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Enter the same password as before, for verification.",
    )

    class Meta:
        """Map the form to the email-only User model."""

        model = User
        fields = ("email", "first_name", "last_name")

    def clean_password2(self) -> str:
        """Ensure both password fields contain the same value."""
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("The two password fields didn't match.")
        return password2

    def save(self, commit: bool = True) -> User:
        """Create the user with a hashed password."""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class UserAdminChangeForm(UserChangeForm):
    """Change form for the email-only User model.

    The stock UserChangeForm maps `username` through ``Meta.field_classes``,
    which adds a phantom username field even though the model has none.
    Clearing ``field_classes`` removes it.
    """

    class Meta:
        """Map the form to the email-only User model without extra fields."""

        model = User
        fields = "__all__"
        field_classes = {}


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Admin for the email-only custom User model."""

    add_form = UserAdminCreationForm
    form = UserAdminChangeForm

    ordering = ("email",)
    list_display = (
        "email",
        "first_name",
        "last_name",
        "role",
        "email_verified",
        "is_staff",
        "is_active",
    )
    list_filter = ("is_staff", "is_superuser", "is_active", "email_verified", "groups")
    search_fields = ("email", "first_name", "last_name")
    filter_horizontal = ("groups", "user_permissions")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Personal info",
            {"fields": ("first_name", "last_name", "role", "email_verified")},
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "password1", "password2"),
            },
        ),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin for the role catalog used in authorization."""

    list_display = ("name", "codename", "description")
    search_fields = ("name", "codename")
    ordering = ("codename",)

from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class AdminRequiredMixin(UserPassesTestMixin):
    """Доступ только для роли admin."""

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and getattr(user, 'is_admin_role', False)

    def handle_no_permission(self):
        raise PermissionDenied('Доступ только для администраторов.')
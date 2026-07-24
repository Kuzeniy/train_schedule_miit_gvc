class RoleMiddleware:
    """Кладёт роль в request для удобства в шаблонах."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.user_role = request.user.role
            request.is_admin_role = request.user.is_admin_role
        else:
            request.user_role = None
            request.is_admin_role = False
        return self.get_response(request)
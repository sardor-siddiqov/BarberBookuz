class RoleSessionExpiryMiddleware:
    timeout_seconds = 300
    tracked_roles = {'barber', 'customer'}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        self._refresh_expiry(request)
        response = self.get_response(request)
        self._refresh_expiry(request)
        return response

    def _refresh_expiry(self, request):
        user = getattr(request, 'user', None)
        if user and user.is_authenticated and getattr(user, 'role', None) in self.tracked_roles:
            request.session.set_expiry(self.timeout_seconds)

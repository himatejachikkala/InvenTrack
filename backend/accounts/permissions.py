from rest_framework.permissions import SAFE_METHODS, BasePermission

DEMO_USERNAME = "inventrack_demo"


class AdminOrReadOnlyDemo(BasePermission):
    """
    The dedicated demo account can only make safe, read-only requests.
    All other authenticated users retain the existing authenticated access.
    """

    message = "Demo access is read-only. Sign in with an administrator account to make changes."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.username == DEMO_USERNAME:
            return request.method in SAFE_METHODS
        return True

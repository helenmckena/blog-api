from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsPostAuthorOrStaffDelete(BasePermission):

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE" and request.user.is_staff:
            return True
        return obj.author_id == request.user.id
from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.auths.views import CustomTokenRefreshView, UserViewSet


router = DefaultRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="users")

urlpatterns = [
    path("token/refresh", CustomTokenRefreshView.as_view(), name="token-refresh"),
    *router.urls,
]
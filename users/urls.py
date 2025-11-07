""" User related views. """

from django.urls import path

from .views import CookieRevokeToken, CustomTokenView, UserCreateView

app_name = "users_api"  # pylint: disable=invalid-name

urlpatterns = [
    path("create/", UserCreateView.as_view(), name="create"),
    path("token/", CustomTokenView.as_view(), name="token"),
    path("revoke/", CookieRevokeToken.as_view(), name="revoke"),
]

""" Cookie based authentication """
# pylint: disable=no-member

from oauth2_provider.models import AccessToken
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class CookieOAuth2Authentication(BaseAuthentication):
    """ 
        authenticate user if its credentials are valid 
        if not it denies access.
    """
    def authenticate(self, request):

        if hasattr(request, "refreshed_tokens"):
            token = request.refreshed_tokens["access_token"]
            is_refreshed = True
        else:
            token = request.COOKIES.get("access_token")
            is_refreshed = False

        if not token:
            raise AuthenticationFailed("No token in cookies.")

        try:
            access_token = AccessToken.objects.get(token=token)
            if access_token.is_expired() and not is_refreshed:
                return AuthenticationFailed("Access token expired.")
            return (access_token.user, access_token)
        except AccessToken.DoesNotExist:
            return AuthenticationFailed("Token invalid, missing from records..")

class SoftCookieOAuth2Authentication(BaseAuthentication):
    """ 
        authenticate user if its credentials are valid  
        if not give restricted access
    """
    def authenticate(self, request):
        if hasattr(request, "refreshed_tokens"):
            token = request.refreshed_tokens["access_token"]
            is_refreshed = True
        else:
            token = request.COOKIES.get("access_token")
            is_refreshed = False

        if not token:
            return None

        try:
            access_token = AccessToken.objects.get(token=token)
            if access_token.is_expired() and not is_refreshed:
                return None
            return (access_token.user, access_token)
        except AccessToken.DoesNotExist:
            return None

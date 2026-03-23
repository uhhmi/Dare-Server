"""Views for User creation"""

from drf_social_oauth2.views import RevokeTokenView, TokenView, ConvertTokenView
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from oauth2_provider.models import Application

from .authentications import CookieOAuth2Authentication

from .models import DareUser
from .serializers import UserSerializer

# Create your views here.

def set_response_cookies (response):
        """Helper to set secure cookies on response"""
        access_token = response.data.get("access_token")
        refresh_token = response.data.get("refresh_token")

        if access_token:
            response.set_cookie(
                key="access_token",
                value=access_token,
                max_age=3600,
                secure=True,
                httponly=True,
                samesite="None",
                path="/"
            )

        if refresh_token:
            response.set_cookie(
                key="refresh_token",
                value=refresh_token,
                max_age=604800,  # 7 days
                secure=True,
                httponly=True,
                samesite="None",
                path="/"
            )

        response.data.pop("access_token", None)
        response.data.pop("refresh_token", None)

        return response

class UserCreateView(APIView):
    throttle_scope = "user"
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            if user:
                json = serializer.data
                return Response(json, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CustomTokenView(TokenView):
    """TokenView with HTTP-only cookie support."""
    throttle_scope = "user"
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = request.data.get("username")
        grant_type = request.data.get("grant_type")

        if grant_type == "password" and not DareUser.objects.filter(email=email).exists():
            return Response(
                data={
                    "error": "invalid_grant",
                    "error_description": "Invalid email, doesn't exists"
                }, status=status.HTTP_404_NOT_FOUND)

        elif not grant_type:
            return Response(
                { "error": "grant_type parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        app = Application.objects.get(name="Dare_Service")

        mutable_data = request.data.copy()

        if not mutable_data.get("client_secret"):
            mutable_data["client_secret"] = app.client_secret
            
        request._full_data = mutable_data

        response = super().post(request, *args, **kwargs)

        # Set cookies on success login
        # Note if revalidation of credentials happens this going to be handle by middleware.
        if response.status_code == status.HTTP_200_OK and grant_type == "password":
            return set_response_cookies(response)
        return response

    
class CustomConvertTokenView(ConvertTokenView):
    """ Custom Convert Token, adds HttpOnlyCookie support. """

    throttle_scope = "user"
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        provider = request.data.get("backend")

        if provider and provider == "google":
            request.data["backend"] = "google-oauth2"
            
        response = super().post(request, *args, **kwargs)

        if response.status_code == status.HTTP_200_OK:
            return set_response_cookies(response)
        return response

class CookieRevokeToken(RevokeTokenView):
    """ Token supporting revoke """
    throttle_classes = []
    authentication_classes = [CookieOAuth2Authentication]

    def post(self, request, *args, **kwargs):
        token_type_hint = request.data.get("token_type_hint")

        if hasattr(request, "refreshed_tokens"):
            token = request.refreshed_tokens.get(
            "refresh_token" if token_type_hint == "refresh_token" else "access_token" 
        )
        else:
            token = request.COOKIES.get(
                "refresh_token" if token_type_hint == "refresh_token" else "access_token" 
            )

        if not token:
            return Response({"detail": "Token not found."}, status=status.HTTP_400_BAD_REQUEST)

        request.META["HTTP_AUTHORIZATION"] = f"Bearer {token}"

        response = super().post(request, *args, **kwargs)

        if response.status_code == 204:

            response.delete_cookie("access_token", path="/", samesite="None")
            response.delete_cookie("refresh_token", path="/", samesite="None")

        return response

"""Token Refresh Middleware"""
# pylint: disable= no-member, line-too-long, broad-exception-caught
import os
import threading

import requests
from django.conf import settings
from oauth2_provider.models import RefreshToken

# Global lock to prevent simultaneous token refreshes
# Investigate this later. i was having trouble with this part it was blocking access from cors.
refresh_lock = threading.Lock()

class TokenRefreshMiddleware:
    """Simple token refresh middleware with locking"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if (request.path in ["/authentication/create/", "/authentication/token/"] or
            request.path.startswith("/admin") or
            request.COOKIES.get("access_token")):
            return self.get_response(request)

        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return self.get_response(request)
        try:
            if not RefreshToken.objects.filter(token=refresh_token).exists():
                return self.get_response(request)
        except Exception:
            # If database is locked or any error, just continue without refresh
            return self.get_response(request)

        if not refresh_lock.acquire(blocking=False):  # Non-blocking acquire
            # If another request is already refreshing, skip this attempt
            return self.get_response(request)

        try:
            response = requests.post(
                f"{settings.BASE_URL}/authentication/token/",
                data={
                    "grant_type": "refresh_token",
                    "client_id": os.environ.get("CLIENT_ID"),
                    "client_secret": os.environ.get("CLIENT_SECRET"),
                    "refresh_token": refresh_token
                },
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Accept": "application/json",
                },
                timeout=3,
                verify=False
            )

            if response.status_code == 200:
                data = response.json()
                request.refreshed_tokens = {
                    "access_token": data.get("access_token"),
                    "refresh_token": data.get("refresh_token")
                }

        except requests.exceptions.RequestException:
            # If any request error occurs, just continue without refresh
            pass
        finally:
            refresh_lock.release()

        return self.get_response(request)


class SetCookiesMiddleware:
    """Simple middleware to set refreshed tokens as cookies"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if (request.path in ["/authentication/create/", "/authentication/token/"] or
            request.path.startswith("/admin") or
            request.COOKIES.get("access_token")):
            return response

        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return response

        if hasattr(request, 'refreshed_tokens') and request.refreshed_tokens:
            response.set_cookie(
                key="access_token",
                value=request.refreshed_tokens["access_token"],
                max_age=3600,
                secure=True,
                httponly=True,
                samesite="None",
                path="/"
            )
            response.set_cookie(
                key="refresh_token",
                value=request.refreshed_tokens["refresh_token"],
                max_age=604800,
                secure=True,
                httponly=True,
                samesite="None",
                path="/"
            )

        return response

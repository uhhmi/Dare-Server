"""Token Refresh Middleware"""
# pylint: disable= no-member, line-too-long, broad-exception-caught
import json
import threading
import logging

from django.utils.timezone import now
from rest_framework.test import APIRequestFactory

from oauth2_provider.models import Application, AccessToken

from .views import CustomTokenView

logger = logging.getLogger(__name__)

_app_cache = None

def get_app():
    global _app_cache
    if _app_cache is None:
        _app_cache = Application.objects.get(name="Dare-Service")
    return _app_cache

# Global lock to prevent simultaneous token refreshes
# Investigate this later. i was having trouble with this part it was blocking access from cors.
# Add some locks cleanup later.
locks = {}
locks_lock = threading.Lock()

def get_lock(token):
    with locks_lock:
        if token not in locks:
            locks[token] = threading.Lock()
        return locks[token]

# Investigate about more deeply how request are constructed and in what they differ between django(vanilla), drf, others
factory = APIRequestFactory()

def refresh_token_internal(refresh_token, client_id, client_secret):
    request = factory.post(
        "/authentication/token/",
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": client_id,
            "client_secret": client_secret,
        },
        format="json"
    )

    response = CustomTokenView.as_view()(request)
    response.render()

    return response.content.decode(), response.status_code

def is_access_token_valid(token):
    try:
        access = AccessToken.objects.get(token=token)
        return access.expires > now()
    except AccessToken.DoesNotExist:
        return False
    
class TokenRefreshMiddleware:
    """Simple token refresh middleware with locking"""
    def __init__(self, get_response):
        self.get_response = get_response

        self.prohibited_paths = (
            "/authentication",
            "/admin",
            "/media",
            "/static",
        )

    def __call__(self, request):
        access_token = request.COOKIES.get("access_token")

        if (
            request.path.startswith(self.prohibited_paths) or
            (access_token and is_access_token_valid(access_token))
        ):
            return self.get_response(request)

        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return self.get_response(request)
        # try:
        #     if not RefreshToken.objects.filter(token=refresh_token).exists():
        #         return self.get_response(request)
        # except Exception:
        #     # If database is locked or any error, just continue without refresh
        #     return self.get_response(request)

        lock = get_lock(refresh_token)
        if not lock.acquire(blocking=False):  # Non-blocking acquire
            # If another request is already refreshing, skip this attempt
            return self.get_response(request)

        try:

            # response = requests.post(
            #     f"{settings.BASE_URL}/authentication/token/",
            #     data={
            #         "grant_type": "refresh_token",
            #         "client_id": os.environ.get("CLIENT_ID"),
            #         "client_secret": os.environ.get("CLIENT_SECRET"),
            #         "refresh_token": refresh_token
            #     },
            #     headers={
            #         "Content-Type": "application/x-www-form-urlencoded",
            #         "Accept": "application/json",
            #     },
            #     timeout=3,
            #     verify=True
            # )

            # if response.status_code == 200:
            #     data = response.json()
            #     request.refreshed_tokens = {
            #         "access_token": data.get("access_token"),
            #         "refresh_token": data.get("refresh_token")
            #     }

            app = get_app()

            client_id = app.client_id
            client_secret = app.client_secret

            body, status = refresh_token_internal(refresh_token, client_id, client_secret)

            if status == 200:

                data = json.loads(body)
                request.refreshed_tokens = {
                    "access_token": data.get("access_token"),
                    "refresh_token": data.get("refresh_token")
                }

        except Exception as e:
            # If any request error occurs, just continue without refresh
            logger.warning(f"Token Refresh failed: {e}")
        finally:
            lock.release()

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

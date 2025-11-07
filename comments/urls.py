"""..."""
# pylint: disable=invalid-name
from rest_framework.routers import DefaultRouter

from .views import CommentsViewset

router = DefaultRouter()
router.register(r"", CommentsViewset, basename="comments")

app_name = "comments_api"

urlpatterns = router.urls

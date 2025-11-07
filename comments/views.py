""" Book comments and collections related views."""
#pylint: disable=no-member
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from users.authentications import CookieOAuth2Authentication

from .models import PersonalComment
from .serializers import PersonalCommentSerializer


class CommentsViewset (ModelViewSet):
    """..."""
    authentication_classes = [CookieOAuth2Authentication]
    permission_classes = [IsAuthenticated]
    serializer_class = PersonalCommentSerializer
    queryset = PersonalComment.objects.none()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

    def get_queryset(self):
        """
            Returns only the current authenticated user's comments
            Overrides the empty base queryset
        """
        return PersonalComment.objects.filter(author=self.request.user)

    def get_serializer(self, *args, **kwargs):
        # Inject logged user in author_id field, of serializer

        if self.request.method == "POST":
            mutable_data = self.request.data.copy()
            mutable_data["author_id"] = self.request.user.id
            kwargs["data"] = mutable_data

        return super().get_serializer(*args, **kwargs)

    def perform_update(self, serializer):
        """
        Ensure users can only update their own comments
        The get_queryset() already filters, but this adds extra protection
        """

        if serializer.instance.author != self.request.user:
            raise PermissionDenied("You can only edit your own comments")
        serializer.save()

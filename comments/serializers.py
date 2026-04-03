""" .. """
# pylint: disable=no-member
from django.contrib.auth import get_user_model
from rest_framework import serializers

from book.models import CollectedBook
from book.serializers.detail import CollectedBookSerializer
from users.serializers import UserSerializer

from .models import PersonalComment

User = get_user_model()

class PersonalCommentSerializer (serializers.ModelSerializer):
    """..."""
    author = UserSerializer(read_only=True)
    book = CollectedBookSerializer(read_only=True)

    author_id = serializers.PrimaryKeyRelatedField(
        source = "author",
        queryset = User.objects.none(),
        write_only = True
    )
    book_id = serializers.PrimaryKeyRelatedField(
        source = "book",
        queryset = CollectedBook.objects.none(),
        write_only = True
    )

    class Meta:
        """..."""
        model = PersonalComment
        fields = ("id", "title", "subtitle", "pin", "paragraph", "created_at", "update_at",
                    "author", "author_id", "book", "book_id")

    def __init__(self, instance=None, data=..., **kwargs):
        super().__init__(instance, data, **kwargs)

        user = self.context.get('user')

        if user and user.is_authenticated:
            self.fields['book_id'].queryset = CollectedBook.objects.filter(user=user)
            self.fields['author_id'].queryset = User.objects.filter(id=user.pk)

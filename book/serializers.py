""" Book Serializer """
# pylint: disable=no-member, missing-class-docstring

from django.contrib.auth import get_user_model
from rest_framework import serializers

from users.serializers import UserSerializer

from .models import Author, Book, CollectedBook, Genre, Language

User = get_user_model()

class GenreSimpleSerializer (serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ("id", "name", "slug", "is_active")

class GenreDetailSerializer (serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = "__all__"

class LanguageSerializer (serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = "__all__"

class AuthorSerializer (serializers.ModelSerializer):
    notable_genres = GenreSimpleSerializer(many=True)

    class Meta:
        model = Author
        fields = "__all__"

class BookSerializer (serializers.ModelSerializer):
    """No extra logic, but here are called the models with which this model maintain relationship"""

    author = AuthorSerializer()
    main_genre = GenreSimpleSerializer()
    genres = GenreSimpleSerializer(many=True)
    language = LanguageSerializer()
    is_collected = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = "__all__"

    def get_is_collected(self, obj):
        """ It provides the is_collected field the neccesary data """
        user = self.context.get('user')
        if not user or not user.is_authenticated:
            return False

        return CollectedBook.objects.filter(
            user=user,
            book=obj
        ).exists()

class CollectedBookSerializer (serializers.ModelSerializer):

    book = BookSerializer(read_only=True)
    user = UserSerializer(read_only=True)

    book_id = serializers.PrimaryKeyRelatedField(
        source='book',
        queryset=Book.objects.all(),
        write_only=True
    )
    user_id = serializers.PrimaryKeyRelatedField(
        source='user',
        queryset=User.objects.all(),
        write_only=True
    )

    class Meta:
        model = CollectedBook
        fields = "__all__"

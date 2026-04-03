""" 
    These serializers are the most detailed and faithful
    to the models. for this they inherit from more simple ones
    check the rest of the files in the directory for best understanding 
"""
# pylint: disable=no-member, missing-class-docstring

from django.contrib.auth import get_user_model
from rest_framework import serializers

from users.serializers import UserSerializer

from .meta import DetailSerializer
from .minimal import (
    GenreMinimalSerializer, ThemeMinimalSerializer, FormatMinimalSerializer,
    AuthorMinimalSerializer, LanguageMinimalSerializer
)

from ..models import Author, Book, CollectedBook, Genre, Format, Theme

User = get_user_model()

# Detailed Serializers Full info display (intended for single object pages.)

class GenreSerializer(DetailSerializer):
    class Meta(DetailSerializer.Meta):
        model = Genre

class ThemeSerializer(DetailSerializer):
    class Meta(DetailSerializer.Meta):
        model = Theme

class FormatSerializer(DetailSerializer):
    class Meta(DetailSerializer.Meta):
        model = Format

class AuthorSerializer(DetailSerializer):
    notable_genres = GenreMinimalSerializer(many=True)
    notable_themes = ThemeMinimalSerializer(many=True)

    class Meta(DetailSerializer.Meta):
        model = Author

class BookSerializer(DetailSerializer):
    main_genre = GenreMinimalSerializer()
    genres = GenreMinimalSerializer(many=True)
    themes = ThemeMinimalSerializer(many=True)
    format = FormatMinimalSerializer()
    author = AuthorMinimalSerializer()
    language = LanguageMinimalSerializer()
    is_collected = serializers.SerializerMethodField()

    class Meta(DetailSerializer.Meta):
        model = Book

    def get_is_collected(self, obj):
        """ It provides the is_collected field the neccesary data """
        user = self.context.get('user')
        if not user or not user.is_authenticated:
            return False

        return CollectedBook.objects.filter(
            user=user,
            book=obj
        ).exists()

class CollectedBookSerializer (DetailSerializer):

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

    class Meta(DetailSerializer.Meta):
        model = CollectedBook

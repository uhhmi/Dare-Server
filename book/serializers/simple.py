from rest_framework import serializers

from .meta import CategorySimpleSerializer, NameSlugImageSerializer
from .minimal import AuthorMinimalSerializer, LanguageMinimalSerializer
from ..models import Genre, Theme, Format, Author, Book

# Simple Serializers intended for basic info display (Images included)

# Genres, Formats and Themes are very much similar. 
# They all were created with the similiar idea.

class GenreSimpleSerializer(CategorySimpleSerializer):
    class Meta(CategorySimpleSerializer.Meta):
        model = Genre

class ThemeSimpleSerializer(CategorySimpleSerializer):
    class Meta(CategorySimpleSerializer.Meta):
        model = Theme

class FormatSimpleSerializer(CategorySimpleSerializer):
    class Meta(CategorySimpleSerializer.Meta):
        model = Format

class AuthorSimpleSerializer (serializers.ModelSerializer):
    class Meta(NameSlugImageSerializer.Meta):
        model = Author
        fields = NameSlugImageSerializer.Meta.fields + ( # quick note for myself 
            "birth_date",                                # here you're already in model author
            "death_date"                                 # so its not neccesary to fetch it with author.birth_date
        )

class BookSimpleSerializer (serializers.ModelSerializer):
    author = AuthorMinimalSerializer()
    language = LanguageMinimalSerializer()

    class Meta:
        model = Book
        fields = ("id", "title", "cover", "release", "slug", "author", "language")

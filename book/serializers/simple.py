from rest_framework import serializers

from .meta import CategorySimpleSerializer, NameSlugImageSerializer
from .minimal import AuthorMinimalSerializer, LanguageMinimalSerializer
from ..models import Genre, Theme, Format, Author, Book

# Simple Serializers intended for basic info display (Images included)

# Genres, Formats and Themes are very much similar. 
# They all were created with the similiar idea.

# rank and search_rank are computed values
# not reflected in the model nor database.

class GenreSimpleSerializer(CategorySimpleSerializer):
    rank = serializers.IntegerField(read_only=True)
    search_rank = serializers.FloatField(read_only=True)
    type = serializers.SerializerMethodField()

    def get_type(self, obj):
        return "genre"
        
    class Meta(CategorySimpleSerializer.Meta):
        model = Genre
        fields = CategorySimpleSerializer.Meta.fields + ("rank", "search_rank", "type")

class ThemeSimpleSerializer(CategorySimpleSerializer):
    class Meta(CategorySimpleSerializer.Meta):
        model = Theme

class FormatSimpleSerializer(CategorySimpleSerializer):
    class Meta(CategorySimpleSerializer.Meta):
        model = Format

class AuthorSimpleSerializer (serializers.ModelSerializer):
    rank = serializers.IntegerField(read_only=True)
    search_rank = serializers.FloatField(read_only=True)
    type = serializers.SerializerMethodField()

    def get_type(self, obj):
        return "author"
        
    class Meta(NameSlugImageSerializer.Meta):
        model = Author
        fields = NameSlugImageSerializer.Meta.fields + ( # quick note for myself 
            "birth_date",                                # here you're already in model author
            "death_date",                                # so its not neccesary to fetch it with author.birth_date
            "nationality",
            "rank",                                      # computed value
            "search_rank",                               # computed value
            "type"                                       # computed value
        )

class BookSimpleSerializer (serializers.ModelSerializer):
    author = AuthorMinimalSerializer()
    language = LanguageMinimalSerializer()

    rank = serializers.IntegerField(read_only=True)
    search_rank = serializers.FloatField(read_only=True)
    type = serializers.SerializerMethodField()

    def get_type(self, obj):
        return "book"
        
    class Meta:
        model = Book
        fields = (
            "id", "title", "cover", "release", "release_date", 
            "slug", "author", "language", "rank", "search_rank", "type"
        )

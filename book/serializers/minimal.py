from .meta import NameSlugSerializer
from ..models import Genre, Theme, Format, Language, Author
# Minimals Serializers...

class GenreMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Genre
        fields = NameSlugSerializer.Meta.fields + ("name_es",)

class ThemeMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Theme
        fields = NameSlugSerializer.Meta.fields + ("name_es",)

class FormatMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Format
        fields = NameSlugSerializer.Meta.fields + ("name_es",)

# Languages by default very minimal
class LanguageMinimalSerializer(NameSlugSerializer):
    class Meta:
        model = Language
        fields = "__all__"

class AuthorMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Author

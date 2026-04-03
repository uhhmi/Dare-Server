from .meta import NameSlugSerializer
from ..models import Genre, Theme, Format, Language, Author
# Minimals Serializers...

class GenreMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Genre

class ThemeMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Theme

class FormatMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Format

# Languages by default very minimal
class LanguageMinimalSerializer (NameSlugSerializer):
    class Meta:
        model = Language
        fields = "__all__"

class AuthorMinimalSerializer(NameSlugSerializer):
    class Meta(NameSlugSerializer.Meta):
        model = Author

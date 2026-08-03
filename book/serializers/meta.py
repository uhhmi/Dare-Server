from rest_framework import serializers

# Meta serializers. Minimal Serialization

class NameSlugSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ("id", "name", "slug")

class NameSlugImageSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ("id", "name", "slug", "picture")

class DetailSerializer(serializers.ModelSerializer):
    class Meta:
        fields = "__all__"

class CategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ("id", "name", "name_es", "picture", "banner", "description", "slug", "is_active")

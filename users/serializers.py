"""User serializer"""
from django.contrib.auth.models import Permission
from rest_framework.serializers import ModelSerializer

from .models import DareUser

class UserSerializer(ModelSerializer):
    """Model based serializer"""
    class Meta:
        """Meta model"""
        model = DareUser
        fields = ("id", "email", "password")

    def create(self, validated_data):
        """redifining create method"""
        password = validated_data.pop("password", None)
        instance = self.Meta.model(**validated_data)
        if password is not None:
            instance.set_password(password)
        instance.save()

        default_perms = [
            "view_book",
            "view_author",
            "view_genre",
            "view_language",
            "view_collectedbook",
            "view_personalcomment",
            "add_collectedbook",
            "add_personalcomment",
            "change_personalcomment",
            "delete_collectedbook",
            "delete_personalcomment"
        ]

        for codename in default_perms:
            try:
                perm = Permission.objects.get(codename=codename)
                instance.user_permissions.add(perm)
            except Permission.DoesNotExist:
                continue

        return instance

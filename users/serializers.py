"""User serializer"""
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
        return instance

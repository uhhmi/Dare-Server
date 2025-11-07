"""Dare users module."""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class CustomUserManager(BaseUserManager):
    """Custom User Manager"""

    def create_superuser(self, email, password, **other_fields):
        """Create super user method"""

        other_fields.setdefault('is_staff', True)
        other_fields.setdefault('is_superuser', True)
        other_fields.setdefault('is_active', True)

        if other_fields.get('is_staff') is not True:
            raise ValueError(
                _('Superuser must be assigned to is_staff=True.'))
        if other_fields.get('is_superuser') is not True:
            raise ValueError(
                _('Superuser must be assigned to is_superuser=True.'))

        return self.create_user(email, password, **other_fields)

    def create_user(self, email, password, **other_fields):
        """Create user method."""
        if not email:
            raise ValueError(_('You must provide an email address'))

        email = self.normalize_email(email)
        user = self.model(email=email, **other_fields)
        user.set_password(password)
        user.save()
        return user

class DareUser(AbstractBaseUser, PermissionsMixin):
    """Dare pdf's site user model."""

    email = models.EmailField(unique=True)
    start_date = models.DateTimeField(default=timezone.now)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    collected_book = models.ManyToManyField(
        'book.Book',
        through='book.CollectedBook',
        related_name='collected_by_users'
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"

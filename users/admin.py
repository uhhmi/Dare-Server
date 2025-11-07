"""DareUser admin Registration"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from users.models import DareUser

# Register your models here.

@admin.register(DareUser)
class AdminDareUser(UserAdmin):
    """User model admin register"""
    model = DareUser
    search_fields = ('email',)
    list_filter = ('email','is_active', 'is_staff')
    ordering = ('-start_date',)
    list_display = ('email', 'is_active', 'is_staff')
    fieldsets = (
        (None, {'fields': ('email',)}),
        ('Permissions', {'fields': (
            'is_staff', 
            'is_active', 
            'is_superuser',
            'groups',
            'user_permissions',
            )}),
        (_("Important dates"), {"fields": ("last_login", "start_date")})
    )
    add_fieldsets = (
         (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "usable_password", "password1", "password2"),
            },
        ),
    )

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'location', 'is_online', 'is_staff']
    list_filter = ['is_online', 'is_staff']
    search_fields = ['username', 'email', 'interests']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('bio', 'avatar', 'location', 'website', 'interests', 'is_online', 'last_seen')}),
    )

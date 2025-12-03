from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'is_online', 'last_seen', 'is_staff']
    list_filter = ['is_online', 'is_staff', 'is_superuser']
    search_fields = ['username', 'email']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('bio', 'avatar', 'is_online', 'last_seen')}),
    )
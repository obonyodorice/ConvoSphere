from django.contrib import admin
from .models import CommunityPost


@admin.register(CommunityPost)
class CommunityPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'community', 'author', 'created_at']
    list_filter = ['community']
    search_fields = ['title', 'content']
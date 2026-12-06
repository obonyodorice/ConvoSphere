from django.conf import settings
from django.db import models


class CommunityPost(models.Model):
    """A discussion started inside a community."""
    community = models.ForeignKey('chat.DiscussionGroup', on_delete=models.CASCADE, related_name='posts')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='community_posts')
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from accounts.models import User
from chat.models import DiscussionGroup
from events.models import Event
from forums.models import ForumPost


def home(request):
    upcoming = Event.objects.filter(event_date__gte=timezone.now())
    return render(request, 'home.html', {
        'total_users': User.objects.count(),
        'total_posts': ForumPost.objects.count(),
        'upcoming_events_count': upcoming.count(),
        'total_groups': DiscussionGroup.objects.count(),
        'upcoming_events': upcoming[:3],
        'recent_posts': ForumPost.objects.select_related('author', 'category')[:4],
        'new_members': User.objects.order_by('-date_joined')[:5],
        'online_count': User.objects.filter(is_online=True).count(),
        'popular_groups': DiscussionGroup.objects.annotate(num=Count('members'), online=Count('members', filter=Q(members__is_online=True))).order_by('-num')[:4],
    })

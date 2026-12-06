from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from chat.models import DiscussionGroup
from events.models import Event
from forums.models import ForumPost
from .forms import SignUpForm, LoginForm, ProfileForm
from .models import User


def _sign_in(request, user):
    login(request, user)
    user.is_online = True
    user.save(update_fields=['is_online'])


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignUpForm(request.POST or None)
    if form.is_valid():
        _sign_in(request, form.save())
        messages.success(request, 'Welcome to ConvoSphere! Complete your profile so people can find you.')
        return redirect('edit_profile')
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if form.is_valid():
        _sign_in(request, form.get_user())
        next_url = request.GET.get('next', '')
        if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect('dashboard')
    return render(request, 'accounts/login.html', {'form': form})


@require_POST
@login_required
def user_logout(request):
    request.user.is_online = False
    request.user.last_seen = timezone.now()
    request.user.save(update_fields=['is_online', 'last_seen'])
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard(request):
    now = timezone.now()
    groups = DiscussionGroup.objects.annotate(
        num=Count('members'), online=Count('members', filter=Q(members__is_online=True))
    ).order_by('-num')
    return render(request, 'accounts/dashboard.html', {
        'featured': groups[:2],
        'popular': groups[2:6],
        'my_groups': request.user.discussion_groups.all()[:6],
        'upcoming_events': Event.objects.filter(event_date__gte=now)[:3],
        'new_members': User.objects.exclude(pk=request.user.pk).order_by('-date_joined')[:4],
        'activity': ForumPost.objects.select_related('author', 'category')[:4],
        'groups_count': request.user.discussion_groups.count(),
        'events_count': request.user.attending_events.filter(event_date__gte=now).count(),
        'posts_count': ForumPost.objects.filter(author=request.user).count(),
    })


@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    return render(request, 'accounts/profile.html', {
        'profile_user': profile_user,
        'groups': profile_user.discussion_groups.all()[:6],
        'posts': ForumPost.objects.filter(author=profile_user)[:5],
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile', username=request.user.username)
    return render(request, 'accounts/edit_profile.html', {'form': form})


@login_required
def members(request):
    q = request.GET.get('q', '').strip()
    online = request.GET.get('online') == '1'
    people = User.objects.filter(is_active=True).order_by('-is_online', 'username')
    if q:
        people = people.filter(
            Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
            | Q(interests__icontains=q) | Q(location__icontains=q)
        )
    if online:
        people = people.filter(is_online=True)
    return render(request, 'accounts/members.html', {
        'page': Paginator(people, 12).get_page(request.GET.get('page')),
        'q': q,
        'online': online,
        'total': User.objects.filter(is_active=True).count(),
        'online_count': User.objects.filter(is_online=True).count(),
        'new_week': User.objects.filter(date_joined__gte=timezone.now() - timedelta(days=7)).count(),
        'topics': ['Tech', 'Design', 'Careers', 'Startups', 'Data', 'Education'],
    })

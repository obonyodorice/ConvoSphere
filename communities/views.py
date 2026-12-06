from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from chat.models import DiscussionGroup
from .forms import CommunityForm, PostForm
from .models import CommunityPost


def _communities():
    """All communities with member and online counts attached."""
    return DiscussionGroup.objects.annotate(
        num=Count('members', distinct=True),
        online=Count('members', filter=Q(members__is_online=True), distinct=True),
    )


@login_required
def community_list(request):
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('cat', '')
    mine = request.GET.get('mine') == '1'
    items = _communities().order_by('-num', 'name')
    if q:
        items = items.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if cat:
        items = items.filter(category=cat)
    if mine:
        items = items.filter(id__in=request.user.discussion_groups.values('id'))
    return render(request, 'communities/list.html', {
        'communities': items,
        'categories': DiscussionGroup.CATEGORIES,
        'q': q, 'cat': cat, 'mine': mine,
        'joined_ids': set(request.user.discussion_groups.values_list('id', flat=True)),
        'total': DiscussionGroup.objects.count(),
    })


@login_required
def community_detail(request, pk):
    community = get_object_or_404(_communities(), pk=pk)
    is_member = community.members.filter(pk=request.user.pk).exists()
    form = PostForm(request.POST or None)
    if request.method == 'POST':
        if not is_member:
            messages.error(request, 'Join this community first to start a discussion.')
            return redirect('community_detail', pk=pk)
        if form.is_valid():
            post = form.save(commit=False)
            post.community = community
            post.author = request.user
            post.save()
            messages.success(request, 'Your discussion is live! 🎉')
            return redirect('community_detail', pk=pk)
    return render(request, 'communities/detail.html', {
        'community': community,
        'is_member': is_member,
        'form': form,
        'posts': community.posts.select_related('author')[:30],
        'members': community.members.order_by('-is_online', 'username')[:12],
    })


@login_required
def community_create(request):
    form = CommunityForm(request.POST or None)
    if form.is_valid():
        community = form.save(commit=False)
        community.created_by = request.user
        community.save()
        community.members.add(request.user)
        messages.success(request, f'{community.name} is ready. Invite people over! 🚀')
        return redirect('community_detail', pk=community.pk)
    return render(request, 'communities/create.html', {'form': form})


@require_POST
@login_required
def community_join(request, pk):
    community = get_object_or_404(DiscussionGroup, pk=pk)
    community.members.add(request.user)
    messages.success(request, f'Welcome to {community.name}! 👋')
    if request.POST.get('from') == 'list':
        return redirect('community_list')
    return redirect('community_detail', pk=pk)


@require_POST
@login_required
def community_leave(request, pk):
    community = get_object_or_404(DiscussionGroup, pk=pk)
    if community.created_by == request.user:
        messages.error(request, "You created this community, so you can't leave it.")
    else:
        community.members.remove(request.user)
        messages.info(request, f'You left {community.name}.')
    return redirect('community_detail', pk=pk)


@require_POST
@login_required
def community_post_delete(request, pk):
    post = get_object_or_404(CommunityPost, pk=pk)
    if request.user in (post.author, post.community.created_by):
        post.delete()
        messages.info(request, 'Discussion deleted.')
    return redirect('community_detail', pk=post.community_id)
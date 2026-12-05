from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from chat.models import DiscussionGroup
from events.models import Event
from forums.models import ForumCategory, ForumPost


class Command(BaseCommand):
    help = 'Adds demo members, groups, discussions and events (password for all: convo1234)'

    def handle(self, *args, **options):
        people = [
            ('wanjiku', 'Wanjiku', 'Kamau', 'Nairobi, Kenya', 'Python, Django, Web design', True),
            ('brian', 'Brian', 'Otieno', 'Mombasa, Kenya', 'Networking, Telecommunications', True),
            ('amina', 'Amina', 'Hassan', 'Kisumu, Kenya', 'Data science, Education', False),
            ('kevin', 'Kevin', 'Mwangi', 'Nakuru, Kenya', 'Entrepreneurship, Career development', False),
            ('faith', 'Faith', 'Chebet', 'Eldoret, Kenya', 'UI design, Mobile apps', True),
        ]
        users = []
        for username, first, last, location, interests, online in people:
            user, created = User.objects.get_or_create(username=username, defaults={
                'first_name': first, 'last_name': last, 'email': f'{username}@example.com',
                'location': location, 'interests': interests, 'is_online': online,
                'bio': f'Hi, I am {first}. I joined ConvoSphere to learn, share and meet people with similar interests.',
            })
            if created:
                user.set_password('convo1234')
                user.save()
            users.append(user)

        groups = [
            ('Kenya Tech Community', 'Developers, designers and tech enthusiasts sharing tips, jobs and project ideas.'),
            ('Campus Alumni Network', 'Graduates staying connected, mentoring students and sharing opportunities.'),
            ('Young Entrepreneurs Hub', 'Start-up ideas, funding leads and lessons from running small businesses.'),
            ('Design & Creatives Corner', 'UI, graphics and branding: share your work and get honest feedback.'),
        ]
        for i, (name, description) in enumerate(groups):
            group, _ = DiscussionGroup.objects.get_or_create(
                name=name, defaults={'description': description, 'created_by': users[i]})
            group.members.add(*users[i:i + 3])

        category, _ = ForumCategory.objects.get_or_create(
            name='General Discussion', defaults={'description': 'Talk about anything community related.'})
        posts = [
            'Which programming language should we learn next as a group?',
            'Tips for landing your first internship',
            'Looking for teammates for a hackathon project',
        ]
        for i, title in enumerate(posts):
            ForumPost.objects.get_or_create(category=category, title=title, defaults={
                'author': users[i], 'content': 'Share your thoughts below, every idea is welcome.'})

        now = timezone.now()
        events = [
            ('Django Study Night', 'Nairobi Garage, Westlands', 5),
            ('Career Talk: Breaking into Tech', 'Online (Google Meet)', 12),
            ('Community Meetup', 'Fort Jesus Gardens, Mombasa', 20),
        ]
        for i, (title, location, days) in enumerate(events):
            event, _ = Event.objects.get_or_create(title=title, defaults={
                'description': 'Come and meet other members, learn something new and make connections.',
                'location': location, 'event_date': now + timedelta(days=days), 'created_by': users[i]})
            event.attendees.add(*users[:i + 2])

        self.stdout.write(self.style.SUCCESS('Demo data added. Log in as wanjiku / convo1234'))

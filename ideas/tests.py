from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Idea, Vote


class VoteTests(TestCase):
    def test_second_vote_is_ignored(self):
        user = User.objects.create_user("rafi", password="pass12345")
        idea = Idea.objects.create(title="Docker", author=user)
        self.client.force_login(user)
        url = reverse("vote", args=[idea.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Vote.objects.filter(idea=idea).count(), 1)


class SubmitTests(TestCase):
    def test_submit_needs_login(self):
        response = self.client.get(reverse("idea_create"))
        self.assertRedirects(response, "/accounts/login/?next=/ideas/new/")

    def test_same_title_is_not_added_twice(self):
        user = User.objects.create_user("rafi", password="pass12345")
        Idea.objects.create(title="Docker", author=user)
        self.client.force_login(user)
        self.client.post(reverse("idea_create"), {"title": "docker"})
        self.assertEqual(Idea.objects.filter(title__iexact="docker").count(), 1)

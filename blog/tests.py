from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Post


class PostSearchAndPaginationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="testauthor",
            password="test-password",
        )
        self.client.login(username="testauthor", password="test-password")

    def test_search_matches_title_content_and_author(self):
        Post.objects.create(
            title="Django Search",
            content="Learn about filtering",
            author=self.user,
        )
        Post.objects.create(
            title="Python Basics",
            content="testauthor writes about loops",
            author=self.user,
        )
        Post.objects.create(
            title="Other Topic",
            content="Nothing relevant",
            author=self.user,
        )

        response = self.client.get(reverse("home"), {"q": "django"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django Search")
        self.assertNotContains(response, "Other Topic")
        self.assertEqual(response.context["query"], "django")

        author_response = self.client.get(reverse("home"), {"q": "testauthor"})
        self.assertContains(author_response, "Django Search")
        self.assertContains(author_response, "Python Basics")

    def test_home_paginates_five_posts_per_page_and_handles_invalid_page(self):
        for index in range(7):
            Post.objects.create(
                title=f"Post {index}",
                content=f"Content {index}",
                author=self.user,
            )

        first_page = self.client.get(reverse("home"))
        second_page = self.client.get(reverse("home"), {"page": 2})
        invalid_page = self.client.get(reverse("home"), {"page": "invalid"})

        self.assertTrue(first_page.context["is_paginated"])
        self.assertEqual(len(first_page.context["posts"]), 5)
        self.assertEqual(second_page.context["page_obj"].number, 2)
        self.assertEqual(len(second_page.context["posts"]), 2)
        self.assertEqual(invalid_page.context["page_obj"].number, 1)

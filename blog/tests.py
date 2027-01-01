from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Category, Post, Tag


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


class PostCategoryAndTagTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="taxonomy-author",
            password="test-password",
        )
        self.client.login(username="taxonomy-author", password="test-password")

    def test_authors_can_create_and_reuse_categories_and_tags(self):
        response = self.client.post(
            reverse("post-create"),
            {
                "title": "First post",
                "content": "Post content",
                "category_names": " Django, Web, django ",
                "tag_names": "Python, Django, python",
            },
        )

        self.assertRedirects(response, reverse("home"))
        first_post = Post.objects.get(title="First post")
        self.assertSetEqual(
            set(first_post.categories.values_list("name", flat=True)),
            {"Django", "Web"},
        )
        self.assertSetEqual(
            set(first_post.tags.values_list("name", flat=True)),
            {"Python", "Django"},
        )

        edit_response = self.client.get(
            reverse("post-update", kwargs={"pk": first_post.pk})
        )
        self.assertEqual(
            edit_response.context["form"].initial["category_names"], "Django, Web"
        )
        self.assertEqual(
            edit_response.context["form"].initial["tag_names"], "Django, Python"
        )

        self.client.post(
            reverse("post-create"),
            {
                "title": "Second post",
                "content": "More content",
                "category_names": "django, News",
                "tag_names": "python",
            },
        )
        second_post = Post.objects.get(title="Second post")

        self.assertEqual(Category.objects.filter(name__iexact="django").count(), 1)
        self.assertEqual(Tag.objects.filter(name__iexact="python").count(), 1)
        self.assertSetEqual(
            set(second_post.categories.values_list("name", flat=True)),
            {"Django", "News"},
        )

        self.client.post(
            reverse("post-update", kwargs={"pk": first_post.pk}),
            {
                "title": "First post",
                "content": "Updated content",
                "category_names": "Research",
                "tag_names": "",
            },
        )
        first_post.refresh_from_db()
        self.assertSetEqual(
            set(first_post.categories.values_list("name", flat=True)),
            {"Research"},
        )
        self.assertFalse(first_post.tags.exists())

    def test_home_filters_by_category_and_tag_and_searches_taxonomy_names(self):
        category = Category.objects.create(name="Django")
        tag = Tag.objects.create(name="beginner")
        matching_post = Post.objects.create(
            title="Getting started",
            content="A guide",
            author=self.user,
        )
        matching_post.categories.add(category)
        matching_post.tags.add(tag)
        other_post = Post.objects.create(
            title="Another topic",
            content="Unrelated",
            author=self.user,
        )

        category_response = self.client.get(
            reverse("home"), {"category": category.pk}
        )
        tag_response = self.client.get(reverse("home"), {"tag": tag.pk})
        combined_response = self.client.get(
            reverse("home"),
            {"category": category.pk, "tag": tag.pk, "q": "django"},
        )

        self.assertEqual(
            list(category_response.context["posts"]),
            [matching_post],
        )
        self.assertEqual(list(tag_response.context["posts"]), [matching_post])
        self.assertEqual(list(combined_response.context["posts"]), [matching_post])
        self.assertNotIn(other_post, combined_response.context["posts"])
        self.assertEqual(combined_response.context["selected_category"], category)
        self.assertEqual(combined_response.context["selected_tag"], tag)

    def test_pagination_preserves_category_and_tag_filters(self):
        category = Category.objects.create(name="Django")
        tag = Tag.objects.create(name="tutorial")
        for index in range(6):
            post = Post.objects.create(
                title=f"Tutorial {index}",
                content="Post content",
                author=self.user,
            )
            post.categories.add(category)
            post.tags.add(tag)

        first_page = self.client.get(
            reverse("home"),
            {"category": category.pk, "tag": tag.pk},
        )
        second_page = self.client.get(
            reverse("home"),
            {"category": category.pk, "tag": tag.pk, "page": 2},
        )

        self.assertContains(first_page, f"category={category.pk}")
        self.assertContains(first_page, f"tag={tag.pk}")
        self.assertEqual(second_page.context["page_obj"].number, 2)
        self.assertEqual(len(second_page.context["posts"]), 1)

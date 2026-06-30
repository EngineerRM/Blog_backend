from django.test import Client, TestCase

from articles.models import Article
from users.models import User


class ArticleTestBase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="author1", password="StrongPass123")
        self.user.regenerate_token()
        self.other_user = User.objects.create_user(username="author2", password="StrongPass123")
        self.other_user.regenerate_token()
        self.auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.user.auth_token}"}
        self.other_auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.other_user.auth_token}"}


class CreateArticleTests(ArticleTestBase):
    def test_create_article_success(self):
        resp = self.client.post(
            "/api/articles",
            data={"title": "Hello", "content": "World"},
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json()["title"], "Hello")

    def test_create_article_requires_auth(self):
        resp = self.client.post(
            "/api/articles",
            data={"title": "Hello", "content": "World"},
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 401)


class ListGetArticleTests(ArticleTestBase):
    def setUp(self):
        super().setUp()
        self.article = Article.objects.create(title="A1", content="C1", author=self.user)

    def test_list_articles(self):
        resp = self.client.get("/api/articles")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 1)

    def test_get_article_not_found(self):
        resp = self.client.get("/api/articles/9999")
        self.assertEqual(resp.status_code, 404)


class UpdateDeleteArticleTests(ArticleTestBase):
    def setUp(self):
        super().setUp()
        self.article = Article.objects.create(title="A1", content="C1", author=self.user)

    def test_update_article_owner_success(self):
        resp = self.client.put(
            f"/api/articles/{self.article.id}",
            data={"title": "Updated"},
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["title"], "Updated")

    def test_update_article_non_owner_forbidden(self):
        resp = self.client.put(
            f"/api/articles/{self.article.id}",
            data={"title": "Hacked"},
            content_type="application/json",
            **self.other_auth_headers,
        )
        self.assertEqual(resp.status_code, 403)

    def test_delete_article_owner_success(self):
        resp = self.client.delete(f"/api/articles/{self.article.id}", **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Article.objects.filter(id=self.article.id).exists())

    def test_delete_article_non_owner_forbidden(self):
        resp = self.client.delete(f"/api/articles/{self.article.id}", **self.other_auth_headers)
        self.assertEqual(resp.status_code, 403)

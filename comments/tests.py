from django.test import Client, TestCase

from articles.models import Article
from comments.models import Comment
from users.models import User


class CommentTestBase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="cuser1", password="StrongPass123")
        self.user.regenerate_token()
        self.other_user = User.objects.create_user(username="cuser2", password="StrongPass123")
        self.other_user.regenerate_token()
        self.auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.user.auth_token}"}
        self.other_auth_headers = {"HTTP_AUTHORIZATION": f"Bearer {self.other_user.auth_token}"}
        self.article = Article.objects.create(title="A1", content="C1", author=self.user)


class CreateCommentTests(CommentTestBase):
    def test_create_comment_success(self):
        resp = self.client.post(
            "/api/comments",
            data={"article_id": self.article.id, "content": "Nice post"},
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json()["content"], "Nice post")

    def test_create_comment_article_not_found(self):
        resp = self.client.post(
            "/api/comments",
            data={"article_id": 9999, "content": "Nice post"},
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(resp.status_code, 404)


class ListGetCommentTests(CommentTestBase):
    def setUp(self):
        super().setUp()
        self.comment = Comment.objects.create(article=self.article, author=self.user, content="C1")

    def test_list_comments_filtered_by_article(self):
        resp = self.client.get(f"/api/comments?article_id={self.article.id}")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 1)

    def test_get_comment_not_found(self):
        resp = self.client.get("/api/comments/9999")
        self.assertEqual(resp.status_code, 404)


class UpdateDeleteCommentTests(CommentTestBase):
    def setUp(self):
        super().setUp()
        self.comment = Comment.objects.create(article=self.article, author=self.user, content="C1")

    def test_update_comment_owner_success(self):
        resp = self.client.put(
            f"/api/comments/{self.comment.id}",
            data={"content": "Updated"},
            content_type="application/json",
            **self.auth_headers,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["content"], "Updated")

    def test_update_comment_non_owner_forbidden(self):
        resp = self.client.put(
            f"/api/comments/{self.comment.id}",
            data={"content": "Hacked"},
            content_type="application/json",
            **self.other_auth_headers,
        )
        self.assertEqual(resp.status_code, 403)

    def test_delete_comment_owner_success(self):
        resp = self.client.delete(f"/api/comments/{self.comment.id}", **self.auth_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Comment.objects.filter(id=self.comment.id).exists())

    def test_delete_comment_non_owner_forbidden(self):
        resp = self.client.delete(f"/api/comments/{self.comment.id}", **self.other_auth_headers)
        self.assertEqual(resp.status_code, 403)

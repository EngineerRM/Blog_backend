from datetime import datetime

from ninja import Schema


class ArticleIn(Schema):
    title: str
    content: str
    category_id: int | None = None


class ArticleUpdate(Schema):
    title: str | None = None
    content: str | None = None
    category_id: int | None = None


class ArticleOut(Schema):
    id: int
    title: str
    content: str
    author_id: int
    category_id: int | None = None
    created_at: datetime
    updated_at: datetime


class MessageOut(Schema):
    detail: str

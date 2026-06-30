from datetime import datetime

from ninja import Schema


class CommentIn(Schema):
    article_id: int
    content: str


class CommentUpdate(Schema):
    content: str


class CommentOut(Schema):
    id: int
    article_id: int
    author_id: int
    content: str
    created_at: datetime
    updated_at: datetime


class MessageOut(Schema):
    detail: str

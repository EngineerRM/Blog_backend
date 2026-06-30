import logging
from typing import List

from ninja import Router

from articles.models import Article
from users.auth import token_auth

from .models import Comment
from .schemas import CommentIn, CommentOut, CommentUpdate, MessageOut

logger = logging.getLogger("blog")
router = Router(tags=["comments"])


@router.post("", auth=token_auth, response={201: CommentOut, 404: MessageOut})
def create_comment(request, payload: CommentIn):
    try:
        article = Article.objects.get(id=payload.article_id)
    except Article.DoesNotExist:
        return 404, {"detail": "Article not found"}

    comment = Comment.objects.create(article=article, content=payload.content, author=request.auth)
    logger.info("Comment created id=%s by user=%s", comment.id, request.auth.username)
    return 201, comment


@router.get("", response=List[CommentOut])
def list_comments(request, article_id: int | None = None):
    qs = Comment.objects.all().order_by("-created_at")
    if article_id is not None:
        qs = qs.filter(article_id=article_id)
    return qs


@router.get("/{comment_id}", response={200: CommentOut, 404: MessageOut})
def get_comment(request, comment_id: int):
    try:
        return 200, Comment.objects.get(id=comment_id)
    except Comment.DoesNotExist:
        return 404, {"detail": "Comment not found"}


@router.put("/{comment_id}", auth=token_auth, response={200: CommentOut, 403: MessageOut, 404: MessageOut})
def update_comment(request, comment_id: int, payload: CommentUpdate):
    try:
        comment = Comment.objects.get(id=comment_id)
    except Comment.DoesNotExist:
        return 404, {"detail": "Comment not found"}

    if comment.author_id != request.auth.id:
        logger.warning(
            "User=%s attempted to edit comment id=%s without permission",
            request.auth.username,
            comment_id,
        )
        return 403, {"detail": "You can only edit your own comments"}

    comment.content = payload.content
    comment.save()
    logger.info("Comment updated id=%s by user=%s", comment.id, request.auth.username)
    return 200, comment


@router.delete("/{comment_id}", auth=token_auth, response={200: MessageOut, 403: MessageOut, 404: MessageOut})
def delete_comment(request, comment_id: int):
    try:
        comment = Comment.objects.get(id=comment_id)
    except Comment.DoesNotExist:
        return 404, {"detail": "Comment not found"}

    if comment.author_id != request.auth.id:
        logger.warning(
            "User=%s attempted to delete comment id=%s without permission",
            request.auth.username,
            comment_id,
        )
        return 403, {"detail": "You can only delete your own comments"}

    comment.delete()
    logger.info("Comment deleted id=%s by user=%s", comment_id, request.auth.username)
    return 200, {"detail": "Comment deleted"}

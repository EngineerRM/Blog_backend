import logging
from typing import List

from ninja import Router

from users.auth import token_auth

from .models import Article
from .schemas import ArticleIn, ArticleOut, ArticleUpdate, MessageOut

logger = logging.getLogger("blog")
router = Router(tags=["articles"])


@router.post("", auth=token_auth, response={201: ArticleOut})
def create_article(request, payload: ArticleIn):
    article = Article.objects.create(
        title=payload.title,
        content=payload.content,
        category_id=payload.category_id,
        author=request.auth,
    )
    logger.info("Article created id=%s by user=%s", article.id, request.auth.username)
    return 201, article


@router.get("", response=List[ArticleOut])
def list_articles(request):
    return Article.objects.all().order_by("-created_at")


@router.get("/{article_id}", response={200: ArticleOut, 404: MessageOut})
def get_article(request, article_id: int):
    try:
        return 200, Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        return 404, {"detail": "Article not found"}


@router.put("/{article_id}", auth=token_auth, response={200: ArticleOut, 403: MessageOut, 404: MessageOut})
def update_article(request, article_id: int, payload: ArticleUpdate):
    try:
        article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        return 404, {"detail": "Article not found"}

    if article.author_id != request.auth.id:
        logger.warning(
            "User=%s attempted to edit article id=%s without permission",
            request.auth.username,
            article_id,
        )
        return 403, {"detail": "You can only edit your own articles"}

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(article, field, value)
    article.save()
    logger.info("Article updated id=%s by user=%s", article.id, request.auth.username)
    return 200, article


@router.delete("/{article_id}", auth=token_auth, response={200: MessageOut, 403: MessageOut, 404: MessageOut})
def delete_article(request, article_id: int):
    try:
        article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        return 404, {"detail": "Article not found"}

    if article.author_id != request.auth.id:
        logger.warning(
            "User=%s attempted to delete article id=%s without permission",
            request.auth.username,
            article_id,
        )
        return 403, {"detail": "You can only delete your own articles"}

    article.delete()
    logger.info("Article deleted id=%s by user=%s", article_id, request.auth.username)
    return 200, {"detail": "Article deleted"}

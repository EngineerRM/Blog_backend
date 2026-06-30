from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI
from ninja_jwt.controller import NinjaJWTDefaultController
from ninja_extra import NinjaExtraAPI

from articles.api import router as articles_router
from comments.api import router as comments_router
from users.api import router as users_router

api = NinjaExtraAPI(title="Blog API", version="1.0.0")
api.register_controllers(NinjaJWTDefaultController)

api.add_router("/auth", users_router)
api.add_router("/articles", articles_router)
api.add_router("/comments", comments_router)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
]

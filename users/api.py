import logging

from django.contrib.auth import authenticate
from ninja import Router

from .auth import token_auth
from .models import User
from .schemas import LoginIn, MessageOut, RegisterIn, TokenOut, UserOut

logger = logging.getLogger("blog")
router = Router(tags=["auth"])


@router.post("/register", response={201: TokenOut, 400: MessageOut})
def register(request, payload: RegisterIn):
    if User.objects.filter(username=payload.username).exists():
        return 400, {"detail": "Username already taken"}

    user = User.objects.create_user(
        username=payload.username,
        password=payload.password,
        email=payload.email or "",
    )
    token = user.regenerate_token()
    logger.info("User registered: %s", user.username)
    return 201, {"token": token, "username": user.username}


@router.post("/login", response={200: TokenOut, 401: MessageOut})
def login(request, payload: LoginIn):
    user = authenticate(request, username=payload.username, password=payload.password)
    if user is None:
        logger.warning("Failed login attempt for username=%s", payload.username)
        return 401, {"detail": "Invalid credentials"}

    if not user.auth_token:
        user.regenerate_token()

    logger.info("User logged in: %s", user.username)
    return 200, {"token": user.auth_token, "username": user.username}


@router.post("/logout", auth=token_auth, response={200: MessageOut})
def logout(request):
    user = request.auth
    logger.info("User logged out: %s", user.username)
    user.regenerate_token()  # invalidate previous token
    return 200, {"detail": "Logged out"}


@router.get("/me", auth=token_auth, response=UserOut)
def me(request):
    return request.auth

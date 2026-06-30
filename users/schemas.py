from ninja import Schema


class RegisterIn(Schema):
    username: str
    password: str
    email: str | None = None


class LoginIn(Schema):
    username: str
    password: str


class TokenOut(Schema):
    token: str
    username: str


class UserOut(Schema):
    id: int
    username: str
    email: str | None = None


class MessageOut(Schema):
    detail: str

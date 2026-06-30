# Blog Backend (тестовое задание)

Стек: Python 3.10+, Django, Django Ninja, PostgreSQL, Docker, Unittest.

## Что реализовано

- Регистрация/логин с кастомным 256-символьным токеном (`/api/auth/register`, `/api/auth/login`)
- Доп. JWT-аутентификация через django-ninja-jwt (`/api/token/pair`, `/api/token/refresh`) — "плюс" из ТЗ
- CRUD статей (`/api/articles`) — редактировать/удалять может только автор
- CRUD комментариев (`/api/comments`) — редактировать/удалять может только автор
- Админка Django (`/admin/`) для пользователей, статей, комментариев, категорий
- Логирование (info/error/warning, логин/логаут, CRUD-операции) в консоль и файлы `logs/info.log`, `logs/error.log`
- Тесты: минимум 2 на каждую ручку (успех + ошибка), `unittest`/`Client` Django

## Запуск через Docker

```bash
cp .env.example .env
docker-compose up --build
```

API будет доступно на `http://localhost:8000/api/`, документация Swagger — на `http://localhost:8000/api/docs`.

Создать суперпользователя:
```bash
docker-compose exec web python manage.py createsuperuser
```

## Запуск тестов

```bash
docker-compose exec web python manage.py test
```

Локально без Docker (sqlite):
```bash
pip install -r requirements.txt
export USE_SQLITE=1
python manage.py migrate
python manage.py test
```

## Структура проекта

```
blog_backend/
├── config/         # settings, urls (NinjaAPI), wsgi
├── users/          # кастомная модель User с auth_token, register/login/logout
├── articles/       # CRUD статей
├── comments/       # CRUD комментариев
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Аутентификация

Токен передаётся в заголовке:
```
Authorization: Bearer <256-символьный токен>
```

## Примечание

Это тестовое задание выполнено в ознакомительных целях. Структура и покрытие тестами — базовые;
для production потребуется добавить rate-limiting, валидацию длины контента, пагинацию списков,
CORS-настройки и CI/CD-пайплайн (упомянут в ТЗ как доп. плюс).

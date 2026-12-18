# Foodgram («Фудграм»)

Сервис для публикации рецептов, подписок на авторов, избранного и списка
покупок. Проект состоит из готового фронтенда на React и бэкенда на
Django REST Framework.

Проект развёрнут по адресу: **http://nikita.zapto.org**

## Стек технологий

- Python 3.12, Django 4.2, Django REST Framework, Djoser
- PostgreSQL 13
- Gunicorn, nginx
- Pillow, drf-extra-fields
- Docker и Docker Compose
- React (готовый фронтенд из учебного проекта)

## Структура проекта

```
backend/    — Django-проект и API
frontend/   — готовый React-фронтенд
data/       — CSV с ингредиентами
docs/       — OpenAPI-спецификация и Redoc
nginx/      — Dockerfile и конфигурация nginx
infra/      — Docker Compose и переменные окружения
tests.yml   — данные администратора для проверки проекта
```

## Запуск в Docker

### Production

1. Создайте файл окружения `infra/.env`:

```env
POSTGRES_DB=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=foodgram_password
DB_HOST=db
DB_PORT=5432

SECRET_KEY=change-me-in-production
DEBUG=False
ALLOWED_HOSTS=89.169.153.177,nikita.zapto.org,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://89.169.153.177,http://nikita.zapto.org,https://nikita.zapto.org

ADMIN_EMAIL=admin@foodgram.ru
ADMIN_PASSWORD=FoodgramAdmin123
ADMIN_USERNAME=admin

DOCKER_USERNAME=karls0n1
```

2. Соберите и запустите контейнеры из корня проекта:

```bash
docker compose -f infra/docker-compose.production.yml \
  --env-file infra/.env up -d --build
```

При старте `backend` автоматически применяет миграции, собирает статику,
загружает ингредиенты и демо-данные, создаёт администратора.

3. Проверьте сервис: `http://nikita.zapto.org`.

### Локальная разработка

```bash
cd infra
docker compose up -d --build
```

## Наполнение базы данных

Команды выполняются внутри контейнера `backend`:

```bash
docker compose -f infra/docker-compose.production.yml \
  --env-file infra/.env exec backend python manage.py load_ingredients
docker compose -f infra/docker-compose.production.yml \
  --env-file infra/.env exec backend python manage.py load_demo_data
docker compose -f infra/docker-compose.production.yml \
  --env-file infra/.env exec backend python manage.py create_admin
```

- `load_ingredients` — загружает ингредиенты из `data/ingredients.csv`.
- `load_demo_data` — идемпотентно создаёт демо-пользователей, теги,
  рецепты, ингредиенты рецептов и избранное. В базе создаётся 9 рецептов,
  из них 4 принадлежат пользователю `anna`.
- `create_admin` — создаёт или обновляет администратора из переменных
  `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_USERNAME`.
- `create_reviewer` — создаёт или обновляет учётную запись ревьюера
  (`review` / `review@admin.ru` / `review1admin`).

## Документация API

- Redoc: http://nikita.zapto.org/api/docs/
- OpenAPI-схема: `docs/openapi-schema.yml`

## Тестовые пользователи

| Роль | Логин / email | Пароль | Вход |
|---|---|---|---|
| Администратор | `admin@foodgram.ru` | `FoodgramAdmin123` | Django admin |
| Ревьюер | `review` / `review@admin.ru` | `review1admin` | Django admin |
| Пользователь | `anna@foodgram.ru` | `Foodgram123` | API |
| Пользователь | `ivan@foodgram.ru` | `Foodgram123` | API |
| Пользователь | `maria@foodgram.ru` | `Foodgram123` | API |

В Django admin вход выполняется по имени пользователя (`review`), в API —
по email.

## Примеры запросов и ответов

### Получение токена

```bash
curl -X POST http://nikita.zapto.org/api/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "review@admin.ru", "password": "review1admin"}'
```

Пример ответа:

```json
{"auth_token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}
```

### Список рецептов

```bash
curl "http://nikita.zapto.org/api/recipes/?limit=2&tags=lunch"
```

Пример ответа (сокращённо):

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "tags": [{"id": 2, "name": "Обед", "slug": "lunch"}],
      "author": {
        "email": "anna@foodgram.ru",
        "id": 1,
        "username": "anna",
        "first_name": "Анна",
        "last_name": "Петрова",
        "is_subscribed": false,
        "avatar": null
      },
      "ingredients": [
        {"id": 1, "name": "картофель", "measurement_unit": "г", "amount": 400}
      ],
      "is_favorited": false,
      "is_in_shopping_cart": false,
      "name": "Куриный суп с картофелем",
      "image": "http://nikita.zapto.org/media/recipes/images/recipe-anna-0.jpg",
      "text": "Наваристый домашний суп...",
      "cooking_time": 50
    }
  ]
}
```

### Создание рецепта

```bash
curl -X POST http://nikita.zapto.org/api/recipes/ \
  -H "Authorization: Token <auth_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Омлет",
    "text": "Взбить яйца и пожарить.",
    "cooking_time": 10,
    "tags": [1],
    "ingredients": [{"id": 1, "amount": 100}],
    "image": "data:image/png;base64,<base64>"
  }'
```

Ответ `201 Created` содержит полное представление созданного рецепта.

### Избранное

```bash
curl -X POST http://nikita.zapto.org/api/recipes/1/favorite/ \
  -H "Authorization: Token <auth_token>"
```

Ответ `201 Created` — краткое представление рецепта. Повторное добавление
возвращает `400 Bad Request`.

### Короткая ссылка

```bash
curl http://nikita.zapto.org/api/recipes/1/get-link/
```

```json
{"short-link": "http://nikita.zapto.org/s/AbC123/"}
```

Переход по короткой ссылке перенаправляет на страницу рецепта.

## Тесты и линтер

```bash
cd backend
python manage.py test
flake8 .
```

Из корня проекта также можно запустить:

```bash
python -m pytest
```

## Авторство

Проект выполнен Никитой (GitHub: [Shapochka2005](https://github.com/Shapochka2005))
в рамках обучения на Яндекс Практикуме.

# FastAPI Resumes

Небольшое приложение на **FastAPI** для работы с базой резюме: регистрация по email, JWT-логин, CRUD по резюме, заглушка «Improve», минимальный веб‑интерфейс (две страницы на чистом HTML+JS).

## Что есть

* Регистрация и вход по JWT (`/auth/register`, `/auth/login`, `/auth/me`).
* CRUD по резюме (`/resumes`, `/resumes/{id}`).
* Заглушка AI: `/resumes/{id}/improve` возвращает тот же текст + ` [Improved]`.
* Мини‑UI:

  * `/` — страница логина/регистрации,
  * `/app` — список/создание/редактирование/улучшение резюме.
* Документация API: `/docs`.
* Alembic миграции.
* Логирование запросов (можно переключать уровень/формат через env).

## Технологии

* **FastAPI**, **SQLAlchemy 2.0**, **PostgreSQL**, **Alembic**
* **JWT** (python‑jose), **passlib\[bcrypt]**
* Docker + Docker Compose (API + Postgres)

---

## Быстрый старт (локально)

**Требования**: Python 3.12, PostgreSQL.

1. Скопируйте пример окружения и подставьте свои значения:

```bash
cp .env.example .env
```

В `.env` по умолчанию ожидается локальная БД:
`DATABASE_URL=postgresql+psycopg://resumes_user:resumes_pass@127.0.0.1:5432/resumes_db`

2. Установите зависимости и примените миграции:

```bash
# через uv (рекомендуется)
uv pip install -r requirements.txt
alembic upgrade head

# или через pip
# python -m venv .venv && source .venv/bin/activate
# pip install -r requirements.txt
# alembic upgrade head
```

3. Запустите сервер:

```bash
uvicorn app.main:app --reload
# Откройте http://127.0.0.1:8000/  и /docs
```

> Если регистрации не было: создайте пользователя через `/` (кнопка Register) или через `/docs` → `POST /auth/register`.

---

## Быстрый старт (Docker/Compose)

1. Скопируйте пример окружения для Docker:

```bash
cp .env.docker.example .env.docker
# замените JWT_SECRET на случайную строку
```

2. Поднимите стек:

```bash
docker compose up -d --build
```

3. Проверьте:

```bash
curl http://127.0.0.1:8000/health   # {"status":"ok"}
```

Откройте UI: `http://127.0.0.1:8000/` и Swagger: `http://127.0.0.1:8000/docs`.

> В compose БД не проброшена наружу (порт 5432). API общается с БД внутри сети Docker. Если нужен доступ с хоста — добавьте `ports: ["5433:5432"]` у сервиса `db`.

---

## Переменные окружения

Минимум:

```
DATABASE_URL=postgresql+psycopg://<user>:<pass>@<host>:<port>/<db>
JWT_SECRET=<your_random_secret>
JWT_ALG=HS256
ACCESS_TOKEN_EXPIRES_MIN=60
```

Дополнительно (опционально для логов):

```
LOG_LEVEL=INFO    # DEBUG/INFO/WARNING/ERROR
LOG_FORMAT=plain  # plain/json
```

Примеры файлов: `.env.example`, `.env.docker.example`.

---

## Структура проекта

```
app/
  api/routes/         # эндпоинты (auth, resumes)
  core/               # конфиг, логирование, middleware
  db/                 # сессия, база моделей
  models/             # SQLAlchemy модели (User, Resume, ResumeImprovement)
  schemas/            # Pydantic‑схемы
  security/           # пароль и JWT утилиты
  main.py             # приложение FastAPI, статика и роутинг UI
static/               # login.html, app.html, styles.css
alembic/              # миграции
Dockerfile, docker-compose.yml, entrypoint.sh
```

---

## API кратко

### Auth

* **POST** `/auth/register` – `{ email, password }` → `201`
* **POST** `/auth/login` – `{ email, password }` → `{ access_token, token_type }`
* **GET** `/auth/me` – профиль текущего пользователя

### Resumes

* **GET** `/resumes` – список текущего пользователя
* **POST** `/resumes` – создать `{ title, content }`
* **GET** `/resumes/{id}` – получить своё резюме
* **PATCH** `/resumes/{id}` – обновить `{ title?, content? }`
* **DELETE** `/resumes/{id}` – удалить
* **POST** `/resumes/{id}/improve` – вернуть `content + " [Improved]"`

Все резюме «приватные», доступны только владельцу (по JWT).

---

## Тесты

Запуск тестов (если нужны):

```bash
pytest -q
```

---

## Логирование

По умолчанию уровень `INFO`, формат «plain». Можно поменять:

```bash
LOG_LEVEL=DEBUG LOG_FORMAT=json uvicorn app.main:app
```

В Docker — просто задать переменные в `.env.docker` и перезапустить `api`.



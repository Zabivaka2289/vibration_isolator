# vibration_isolator — «Виброизоляция оборудования»

Веб-сервис каталога виброизоляторов (услуга = `vibration_isolator`).
FastAPI + PostgreSQL (SQLAlchemy, Alembic) + MinIO (фото/видео) + Redis (сессии, ЛР-4).

- ЛР-2 — HTML-сайт: Плитка, Лента, Добавить (`/`, `/feed`, `/add`)
- **ЛР-3 — REST API: 10 методов** (`/api/...`), описаны ниже
- ЛР-4 — сессии и куки (`/login`, `/profile`, `/api/vibration_isolator_users/...`)

## Запуск

```bash
docker-compose up -d                  # PostgreSQL (порт 55432) + Adminer (8081) + Redis (56379)
python -m venv venv
venv\Scripts\activate                 # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head                  # миграции 0001 → 0002 → 0003
# чистая база: Adminer http://localhost:8081 → «SQL-команда» → sql/seed.sql
python main.py                        # http://127.0.0.1:8001 , Swagger: /docs
```
MinIO должен быть запущен: API `http://localhost:9000`, консоль `http://localhost:9001`, бакет `media`.
Логин/пароль MinIO — в `.env` (`MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`).

---

## Таблицы БД

### `users` — пользователи
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | идентификатор |
| username | VARCHAR(255), UNIQUE | нет | логин (= email) |
| email | VARCHAR(255), UNIQUE | нет | почта, используется для входа |
| password_hash | VARCHAR(255) | нет | **пароль** в виде хеша PBKDF2-SHA256 с солью |
| name | VARCHAR(100) | **да** | имя |
| role | VARCHAR(20) | нет | `user` / `moderator` |

### `vibration_isolators` — услуги (виброизоляторы)
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | системное |
| title | VARCHAR(100) | нет | название — заполняет пользователь |
| stiffness | INTEGER | нет | жёсткость, Н/мм — заполняет пользователь |
| freq | FLOAT | нет | собственная частота, Гц — заполняет пользователь |
| description | VARCHAR(500) | **да** | описание — необязательно |
| image | VARCHAR(255) | **да** | имя файла фото в MinIO (например `vibration_isolator_image_3f9a1c2b.png`) |
| video | VARCHAR(255) | **да** | имя файла видео в MinIO |
| status | VARCHAR(20) | нет | системное: `draft` → `published` → `deleted` |
| creator_id | INTEGER, FK → users.id | нет | системное: создатель |

### `likes` — лайки (многие-ко-многим users ↔ vibration_isolators)
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | идентификатор |
| user_id | INTEGER, FK → users.id | нет | кто лайкнул |
| vibration_isolator_id | INTEGER, FK → vibration_isolators.id | нет | что лайкнули |

Связи: users 1 — 0..* vibration_isolators (создатель); users 1 — 0..* likes; vibration_isolators 1 — 0..* likes.

(ЛР-4 дополнительно: таблица `vibration_isolator_requests` — заявки пользователей, см. раздел ЛР-4.)

---

## ЛР-3. REST API — 10 методов

Все адреса начинаются с `/api`. Ответы — JSON. Ошибки: 400 (валидация / нельзя сменить статус),
403 (чужая услуга), 404 (нет записи или она удалена).

### Домен услуг — `/api/vibration_isolators`

| № | Метод | URL | Что делает | Ответ |
|---|---|---|---|---|
| 1 | GET | `/api/vibration_isolators?search=&min_stiffness=&max_stiffness=&min_freq=&max_freq=` | список **опубликованных** с фильтрацией; признак `is_mine` 0/1 — создатель = текущий пользователь | 200, массив |
| 2 | GET | `/api/vibration_isolators/feed` | лента: первая опубликованная карточка; признак `is_liked` 0/1 — текущий пользователь лайкнул | 200 |
|   | GET | `/api/vibration_isolators/feed?id=1&next=true` | лента по id: следующая карточка после id (после последней — снова первая) | 200 |
| 3 | GET | `/api/vibration_isolators/draft` | черновик текущего пользователя (не более 1), **id не указывается** | 200 / 404 |
| 4 | POST | `/api/vibration_isolators` | добавление: form-data `title`, `stiffness`, `freq`, `description` + **файлы** `image`, `video` → MinIO, в БД — имена файлов (латиница). Создаётся черновик; если черновик уже есть — он обновляется | 201 |
| 5 | PUT | `/api/vibration_isolators/{id}/publish` | публикация: `draft` → `published`. Только своя услуга, только из черновика | 200 / 400 / 403 |
| 6 | DELETE | `/api/vibration_isolators/{id}` | удаление — только soft delete (`status = deleted`). Только своя услуга | 204 / 403 / 404 |
| 7 | POST | `/api/vibration_isolators/{id}/like` | лайк от текущего пользователя: тело `{"like": 1}` ставит, `{"like": 0}` отменяет | 200 |

### Домен пользователя — `/api/vibration_isolator_users`

| № | Метод | URL | Что делает | Ответ |
|---|---|---|---|---|
| 8 | POST | `/api/vibration_isolator_users/register` | регистрация: `{"email", "password", "name"}`, роль `user`, пароль хранится хешем | 201 / 409 |
| 9 | POST | `/api/vibration_isolator_users/login` | аутентификация (в ЛР-3 — заглушка по заданию; реализована в ЛР-4: кука сессии) | 200 / 401 |
| 10 | POST | `/api/vibration_isolator_users/logout` | деавторизация (заглушка ЛР-3; в ЛР-4 удаляет сессию) | 200 |

### Примеры ответов
```json
// 1. GET /api/vibration_isolators?search=Пружин
[{"id": 1, "title": "Пружинный АР-120", "stiffness": 45, "freq": 4.2, "description": "...",
  "image_url": "http://localhost:9000/media/vibro1.png", "video_url": "http://localhost:9000/media/vibro1.mp4",
  "is_mine": 1}]

// 2. GET /api/vibration_isolators/feed
{"id": 1, "title": "Пружинный АР-120", "stiffness": 45, "freq": 4.2, "description": "...",
 "image_url": "...", "video_url": "...", "likes": 0, "is_liked": 0}

// 4. POST /api/vibration_isolators  (и 3. GET /draft, 5. PUT /publish)
{"id": 6, "title": "Пружинный ТЕСТ-60", "stiffness": 60, "freq": 4.8, "description": "...",
 "image_url": "http://localhost:9000/media/vibration_isolator_image_3f9a1c2b.png",
 "video_url": "http://localhost:9000/media/vibration_isolator_video_8d01e5aa.mp4", "status": "draft"}

// 7. POST /api/vibration_isolators/1/like   {"like": 1}
{"vibration_isolator_id": 1, "is_liked": 1, "likes": 1}
```

### Бизнес-правила статусов
```
draft (черновик) ──PUT /publish──▶ published (опубликован) ──DELETE──▶ deleted (удалён)
        └──────────────────────────────DELETE──────────────────────────────▶ deleted
```
- Статусы нельзя менять с любого на любой: у создателя **два разных метода** — публикация и удаление.
- Вернуть в черновик нельзя. Повторная публикация → 400.
- Записи `deleted` на клиент не передаются (404). В списке и ленте — только `published`.
- Системные поля (`id`, `status`, `creator_id`) с клиента не принимаются: в DTO их нет,
  лишние поля → 400. Они вычисляются на бэкенде.

### Функция-singleton текущего пользователя
`core/vibration_isolator_current_user.py` — пользователь-создатель зафиксирован **константой**
`VIBRATION_ISOLATOR_CURRENT_USER_ID = 1`. Класс `VibrationIsolatorCurrentUser` создаёт объект один раз
(`__new__`), функция `get_vibration_isolator_current_user()` всегда возвращает его же.
Все методы домена услуг получают пользователя только так:
`user: VibrationIsolatorCurrentUser = Depends(get_vibration_isolator_current_user)`.

### Модели и сериализаторы
- **Модели** (`models/`, SQLAlchemy ORM): `VibrationIsolator`, `User`, `Like` — классы-таблицы.
  У `VibrationIsolator` вычисляемые свойства `image_url`, `video_url`: имя файла из БД → полный адрес MinIO.
- **Сериализаторы** (`modules/vibration_isolator/dto/`, Pydantic):
  - входные: `VibrationIsolatorCreateDto` (поля «Далее» + проверки), `VibrationIsolatorFiltersDto`,
    `VibrationIsolatorLikeDto` (`like: 0 | 1`);
  - выходные: `VibrationIsolatorListItemDto` (+`is_mine`), `VibrationIsolatorFeedItemDto` (+`likes`, `is_liked`),
    `VibrationIsolatorDraftDto` (+`status`), `VibrationIsolatorLikeResultDto`.
  `from_attributes=True` — DTO собирается прямо из объекта модели.

### Слои (как в NestJS)
`controllers/` (маршруты) → `services/` (бизнес-логика, MinIO) → `repositories/` (ORM-запросы) → `models/`.

Postman: импорт `postman/vibration_isolator_lr3.postman_collection.json` (10 запросов по порядку).
SELECT-запросы для проверки данных: `sql/lr3_checks.sql`.

---

## ЛР-2. HTML-страницы
| Адрес | Страница |
|---|---|
| `/` | Плитка (поиск) |
| `/filter` | фильтр по жёсткости |
| `/feed`, `/vibration_isolator/{id}` | Лента (кнопка «Далее») |
| `/add` | Добавить: фото, видео → «Далее»: название, жёсткость, частота, описание |
| `/profile` | Профиль / вход (ЛР-4) |

Страница «Добавить» использует ту же бизнес-логику, что и API (черновик → публикация, файлы в MinIO).

---

## Структура проекта
```text
vibration_isolator/
├── alembic/versions/            — миграции 0001 (таблицы), 0002 (поля пользователя, заявки), 0003 (статусы, создатель, файлы)
├── api/                         — HTML-страницы (ЛР-2, ЛР-4)
├── core/
│   ├── config.py                — настройки из .env
│   ├── vibration_isolator_current_user.py — функция-singleton текущего пользователя (ЛР-3)
│   └── vibration_isolator_security.py     — хеширование паролей
├── db/                          — подключение к БД
├── models/                      — ORM-модели: vibration_isolator, user, like, vibration_isolator_request
├── modules/
│   ├── vibration_isolator/      — домен услуг: controllers, services, repositories, dto
│   ├── vibration_isolator_auth/ — домен пользователя: register / login / logout, guard сессии
│   └── vibration_isolator_session/, vibration_isolator_user/, vibration_isolator_request/ — ЛР-4
├── templates/, static/          — шаблоны и стили
├── postman/                     — коллекции Postman ЛР-3 и ЛР-4
├── sql/                         — seed.sql, lr3_checks.sql
├── er/                          — ER-диаграмма (StarUML .mdj + PDF A4)
├── uml/                         — диаграмма классов (PDF A4)
└── docker-compose.yml, .env, requirements.txt, main.py
```

---

# ЛР-4. Сессии и куки (FastAPI вместо NestJS)

Регистрация и вход через **куку сессии**, сессии хранятся в **Redis**, ролевая модель **user / moderator**,
заявки автоматически привязываются к автору из сессии. HTML-демо — Jinja2 (вместо Handlebars), API — в Swagger `/docs`.

## Как работает сессия
1. `POST /api/vibration_isolator_users/login` — сервер проверяет email и пароль (хеш PBKDF2 из БД).
2. Генерирует случайный `sessionId` и пишет в Redis: `vibration_isolator_session:<sessionId> → <userId>`, TTL 1 час.
3. Отвечает заголовком `Set-Cookie: vibration_isolator_session_id=<sessionId>; HttpOnly; SameSite=lax; Max-Age=3600`.
4. Браузер / Postman сам отправляет куку в каждом запросе; «guard» находит сессию в Redis → пользователь.
5. `logout` удаляет запись из Redis — кука сразу перестаёт работать (401).

## Соответствие NestJS → FastAPI

| NestJS (методичка) | FastAPI (этот проект) |
|---|---|
| `User` / `Request` (Sequelize) | `models/user.py`, `models/vibration_isolator_request.py` (SQLAlchemy) + миграция `0002` |
| `SessionService` (ioredis) | `modules/vibration_isolator_session/vibration_isolator_session_service.py` (redis-py) |
| `UserService` | `modules/vibration_isolator_user/vibration_isolator_user_service.py` |
| `AuthService` | `modules/vibration_isolator_users/vibration_isolator_auth_service.py` |
| `AuthController` + `res.cookie(...)` | `modules/vibration_isolator_users/vibration_isolator_auth_controller.py` (`response.set_cookie`) |
| `SessionGuard` + `@UseGuards` | `modules/vibration_isolator_users/vibration_isolator_session_guard.py` (`Depends`) |
| `RequestService` / `RequestController` | `modules/vibration_isolator_request/*` |
| `login.hbs`, `profile.hbs`, `AppController` | `templates/vibration_isolator_login.html`, `_register.html`, `_profile.html`, `api/vibration_isolator_auth_pages.py` |
| `cookie-parser` | встроено: `request.cookies` |
| Swagger `.addCookieAuth('sessionId')` | `APIKeyCookie` → кнопка **Authorize** в `/docs` |

## Маршруты API

| Метод | Адрес | Доступ |
|---|---|---|
| POST | `/api/vibration_isolator_users/register` | все, ответ 201 (повтор email → 409) |
| POST | `/api/vibration_isolator_users/login` | все, ставит куку |
| POST | `/api/vibration_isolator_users/logout` | удаляет сессию и куку |
| GET | `/api/vibration_isolator_users/me` | нужна кука (иначе 401) |
| POST | `/api/vibration_isolator_requests` | нужна кука; `author_id` из сессии |
| GET | `/api/vibration_isolator_requests` | user — свои, moderator — все |
| GET | `/api/vibration_isolator_requests/{id}` | своя или moderator, иначе 403 |
| PUT | `/api/vibration_isolator_requests/{id}/status` | только moderator, иначе 403 |

HTML: `/login`, `/register`, `/profile` (без куки → редирект на `/login`), кнопка «Выход».

## Учётные записи
- Модератор (создаётся миграцией из `test_user`): **moderator@vibration.ru / 123**
- Обычный пользователь — регистрируется сам (роль `user`).

## Запуск
```bash
pip install -r requirements.txt   # добавилась библиотека redis
docker-compose up -d              # + контейнер vibration_isolator_redis (порт 56379)
alembic upgrade head              # миграция 0002: поля users + таблица заявок
python main.py
```
Postman: импорт `postman/vibration_isolator_lr4.postman_collection.json` (13 запросов по порядку).

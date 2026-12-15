# vibration_isolator — «Виброизоляция оборудования»

Веб-сервис каталога виброизоляторов (услуга = `vibration_isolator`).
FastAPI + PostgreSQL (SQLAlchemy, Alembic) + MinIO (фото/видео) + Redis (сессии, ЛР-4).

- ЛР-2 — HTML-сайт: Плитка, Лента, Добавить (`/`, `/feed`, `/add`)
- **ЛР-3 — REST API: 10 методов** (`/api/...`), описаны ниже
- **ЛР-4 — авторизация: сессии в Redis + куки, Swagger** (`/docs`), описано в конце

## Тема
**Виброизоляция оборудования** — каталог виброизоляторов. Услуга = виброизолятор (`vibration_isolator`).
- Поля по теме: **жёсткость** `stiffness`, Н/мм и **собственная частота** `freq`, Гц.
- Фильтрация (плитка, `GET /api/vibration_isolators`): по **жёсткости** от и до (`min_stiffness`, `max_stiffness`).
- Стек: FastAPI. Все имена в коде, файлах и адресах — с приставкой `vibration_isolator`.

### Цвета (static/css/vibration_isolator_style.css)
| Элемент | Цвет |
|---|---|
| Фон | `#0D0D0D` (`--bg`), вокруг «телефона» `#2B2B2B` |
| Текст | `#FFFFFF` (`--text`), второстепенный `#AAAAAA` (`--muted`) |
| Кнопка | `#FFD700` (`--accent`, жёлтый) с текстом `#0D0D0D` |
| Карточка | `#1A1A1A` (`--card`), рамка `#2A2A2A` (`--line`) |
| Шапка (хедер) и нижняя панель навигации | `#1A1A1A` (`--card`), заголовок и активный пункт `#FFD700`, неактивный пункт `#777777` |
| Лайк | `#FF4757` (`--like`) |

## Запуск

```bash
docker-compose up -d                  # PostgreSQL (порт 55432) + Adminer (8081) + Redis (56379)
python -m venv venv
venv\Scripts\activate                 # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head                  # миграции 0001 → … → 0006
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
| title | VARCHAR(100) | нет | название — шаг «Далее» |
| image | VARCHAR(255) | нет | имя файла фото в MinIO (например `vibration_isolator_image_3f9a1c2b.png`) — шаг «Далее», обязательно |
| video | VARCHAR(255) | нет | имя файла видео в MinIO — шаг «Далее», обязательно |
| description | VARCHAR(500) | **да** | краткое описание — шаг «Опубликовать», необязательно |
| stiffness | INTEGER | **да** | жёсткость, Н/мм — шаг «Опубликовать» (у черновика пусто) |
| freq | FLOAT | **да** | собственная частота, Гц — шаг «Опубликовать» (у черновика пусто) |
| status | VARCHAR(20) | нет | системное: `draft` → `published` → `deleted` |
| creator_id | INTEGER, FK → users.id | нет | системное: создатель |
| created_at | TIMESTAMP | нет | системное: дата создания (кнопка «Далее») |
| formed_at | TIMESTAMP | **да** | системное: дата формирования (кнопка «Опубликовать») |

### `likes` — лайки (многие-ко-многим users ↔ vibration_isolators)
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | идентификатор |
| user_id | INTEGER, FK → users.id | нет | кто лайкнул |
| vibration_isolator_id | INTEGER, FK → vibration_isolators.id | нет | что лайкнули |

### `vibration_isolator_attributes` — атрибуты (дополнительные поля услуги)
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | идентификатор |
| name | VARCHAR(100), UNIQUE | нет | наименование атрибута («Максимальная нагрузка», «Материал», …) |
| unit | VARCHAR(20) | **да** | единица измерения (кг, мм, °C, %) |

### `vibration_isolator_attribute_values` — значения атрибутов (вертикальная таблица, многие-ко-многим attributes ↔ vibration_isolators)
| Поле | Тип | NULL | Описание |
|---|---|---|---|
| id | INTEGER, PK | нет | идентификатор |
| vibration_isolator_id | INTEGER, FK → vibration_isolators.id | нет | услуга |
| attribute_id | INTEGER, FK → vibration_isolator_attributes.id | нет | атрибут |
| value | VARCHAR(255) | нет | значение атрибута у этой услуги |

Пара (vibration_isolator_id, attribute_id) уникальна. Список наименований атрибутов и их значений выводится
на странице «Подробнее» (`/vibration_isolator/{id}`) и в ответе ленты `GET /api/vibration_isolators/feed` (поле `attributes`).

Связи: users 1 — 0..* vibration_isolators (создатель); users 1 — 0..* likes; vibration_isolators 1 — 0..* likes;
vibration_isolators 1 — 0..* vibration_isolator_attribute_values; vibration_isolator_attributes 1 — 0..* vibration_isolator_attribute_values.


---

## ЛР-3. REST API — 10 методов

Все адреса начинаются с `/api`. Ответы — JSON. Ошибки: 400 (валидация / нельзя сменить статус),
403 (чужая услуга), 404 (нет записи или она удалена).

### Домен услуг — `/api/vibration_isolators`

| № | Метод | URL | Что делает | Ответ |
|---|---|---|---|---|
| 1 | GET | `/api/vibration_isolators?search=&min_stiffness=&max_stiffness=` | список **опубликованных** с фильтрацией; признак `is_mine` 0/1 — создатель = текущий пользователь | 200, массив |
| 2 | GET | `/api/vibration_isolators/feed` | лента: без параметров — первая опубликованная карточка (точка входа в ленту), `?id=N&next=true` — следующая после N; признаки `is_liked` 0/1 (я лайкнул) и `is_mine` 0/1 (моя карточка) | 200 |
|   | GET | `/api/vibration_isolators/feed?id=1&next=true` | лента по id: следующая карточка после id (после последней — снова первая) | 200 |
| 3 | GET | `/api/vibration_isolators/draft` | черновик текущего пользователя (не более 1), **id не указывается** | 200 / 404 |
| 4 | POST | `/api/vibration_isolators` | добавление, шаг **«Далее»**: ровно 3 обязательных поля form-data — `title` + **файлы** `image`, `video` → MinIO, в БД — имена файлов (латиница). Создаётся черновик (`created_at`). Если черновик уже есть — 409 | 201 / 409 |
| 5 | PUT | `/api/vibration_isolators/{id}/publish` | публикация, шаг **«Опубликовать»**: JSON `{"description", "stiffness", "freq"}`, `draft` → `published`, `formed_at` = сейчас. Только своя услуга, только из черновика | 200 / 400 / 403 |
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
 "image_url": "...", "video_url": "...", "likes": 0, "is_liked": 0, "is_mine": 1}

// 4. POST /api/vibration_isolators  (form-data: title, image, video)  — и 3. GET /draft
{"id": 6, "title": "Пружинный ТЕСТ-60", "stiffness": null, "freq": null, "description": null,
 "image_url": "http://localhost:9000/media/vibration_isolator_image_3f9a1c2b.png",
 "video_url": "http://localhost:9000/media/vibration_isolator_video_8d01e5aa.mp4",
 "status": "draft", "created_at": "2026-11-02T14:05:11", "formed_at": null}

// 5. PUT /api/vibration_isolators/6/publish   {"description": "...", "stiffness": 60, "freq": 4.8}
{"id": 6, "title": "Пружинный ТЕСТ-60", "stiffness": 60, "freq": 4.8, "description": "...",
 "image_url": "...", "video_url": "...", "status": "published",
 "created_at": "2026-11-02T14:05:11", "formed_at": "2026-11-02T14:07:40"}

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
- Добавление в два шага, как на странице «Добавить»: «Далее» (название, фото, видео) создаёт черновик,
  «Опубликовать» (описание, жёсткость, частота) публикует его. Черновик у пользователя только один.
- Системные поля (`id`, `status`, `creator_id`, `created_at`, `formed_at`) с клиента не принимаются: в DTO их нет,
  лишние поля → 400. Они вычисляются на бэкенде.

### Функция-singleton текущего пользователя
`core/vibration_isolator_current_user.py` — пользователь-создатель зафиксирован **константой**
`VIBRATION_ISOLATOR_CURRENT_USER_ID = 1`. Класс `VibrationIsolatorCurrentUser` создаёт объект один раз
(`__new__`), функция `get_vibration_isolator_current_user()` всегда возвращает его же.
В ЛР-3 все методы домена услуг получали пользователя только так:
`user: VibrationIsolatorCurrentUser = Depends(get_vibration_isolator_current_user)`.
**В ЛР-4 REST API берёт пользователя из сессии** (см. ниже); singleton остался только для HTML-страниц ЛР-2.

### Модели и сериализаторы
- **Модели** (`models/`, SQLAlchemy ORM): `VibrationIsolator`, `User`, `Like` — классы-таблицы.
  У `VibrationIsolator` вычисляемые свойства `image_url`, `video_url`: имя файла из БД → полный адрес MinIO.
- **Сериализаторы** (`modules/vibration_isolator/dto/`, Pydantic):
  - входные: `VibrationIsolatorCreateDto` (шаг «Далее»: название), `VibrationIsolatorPublishDto`
    (шаг «Опубликовать»: описание, жёсткость, частота), `VibrationIsolatorFiltersDto`,
    `VibrationIsolatorLikeDto` (`like: 0 | 1`);
  - выходные: `VibrationIsolatorListItemDto` (+`is_mine`), `VibrationIsolatorFeedItemDto` (+`likes`, `is_liked`),
    `VibrationIsolatorDraftDto` (+`status`, `created_at`, `formed_at`), `VibrationIsolatorLikeResultDto`.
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
| `/add` | Добавить, 2 шага: (1) название, фото, видео → «Далее» (черновик); (2) описание, жёсткость, частота → «Опубликовать» |
| `/profile` | Профиль / вход (ЛР-4) |

Страница «Добавить» использует ту же бизнес-логику, что и API (черновик → публикация, файлы в MinIO).

---

## Структура проекта
```text
vibration_isolator/
├── alembic/versions/            — миграции 0001 (таблицы), 0002 (поля пользователя, заявки), 0003 (статусы, создатель, файлы), 0004 (2 шага добавления, даты), 0005 (удаление таблицы заявок), 0006 (фото и видео обязательны)
├── api/                         — HTML-страницы (ЛР-2, ЛР-4)
├── core/
│   ├── config.py                — настройки из .env
│   ├── vibration_isolator_current_user.py — функция-singleton текущего пользователя (ЛР-3)
│   └── vibration_isolator_security.py     — хеширование паролей
├── db/                          — подключение к БД
├── models/                      — ORM-модели: vibration_isolator, user, like
├── modules/
│   ├── vibration_isolator/      — домен услуг: controllers, services, repositories, dto
│   ├── vibration_isolator_auth/ — домен пользователя: register / login / logout, guard сессии
│   └── vibration_isolator_session/, vibration_isolator_user/ — ЛР-4 (Redis-сессии, таблица users)
├── templates/, static/          — шаблоны и стили
├── postman/                     — коллекции Postman ЛР-3 и ЛР-4
├── sql/                         — seed.sql, lr3_checks.sql
├── er/                          — ER-диаграмма (StarUML .mdj + PDF A4)
├── uml/                         — диаграмма классов (PDF A4)
└── docker-compose.yml, .env, requirements.txt, main.py
```

---

# ЛР-4. Авторизация (сессии + куки) и Swagger

Авторизация через **сессии в Redis и куку** (для FastAPI, как для NestJS в задании).
Создатель услуги (`creator_id`) при «Далее» **подставляется из сессии автоматически**.
Swagger: `http://127.0.0.1:8001/docs` — у каждого метода есть описание и коды ответов.

## Как работает сессия
1. `POST /api/vibration_isolator_users/login` — сервер проверяет email и пароль (хеш PBKDF2 из БД).
2. Генерирует случайный `sessionId` и пишет в Redis:
   `vibration_isolator_session:<sessionId> → {"user_id": 1, "email": "moderator@vibration.ru", "name": "Модератор"}`, TTL 1 час.
3. Отвечает заголовком `Set-Cookie: vibration_isolator_session_id=<sessionId>; HttpOnly; SameSite=lax; Max-Age=3600`.
4. Браузер сам отправляет куку в каждом запросе (в Postman — заголовок `Cookie`); guard находит сессию в Redis → пользователь.
5. `logout` удаляет запись из Redis — кука сразу перестаёт работать (401).

## Доступ к методам

| № | Метод | Адрес | Гость (без куки) | Создатель (с кукой) |
|---|---|---|---|---|
| 1 | GET | `/api/vibration_isolators` | ✔ (`is_mine` = 0) | ✔ (`is_mine` 0/1) |
| 2 | GET | `/api/vibration_isolators/feed` | ✔ (`is_liked`, `is_mine` = 0) | ✔ (`is_liked`, `is_mine` 0/1) |
| 3 | GET | `/api/vibration_isolators/draft` | 401 | ✔ 🔒 |
| 4 | POST | `/api/vibration_isolators` | 401 | ✔ 🔒 `creator_id` из сессии |
| 5 | PUT | `/api/vibration_isolators/{id}/publish` | 401 | ✔ 🔒 (чужая → 403) |
| 6 | DELETE | `/api/vibration_isolators/{id}` | 401 | ✔ 🔒 (чужая → 403) |
| 7 | POST | `/api/vibration_isolators/{id}/like` | 401 | ✔ 🔒 |
| 8 | POST | `/api/vibration_isolator_users/register` | ✔ | ✔ |
| 9 | POST | `/api/vibration_isolator_users/login` | ✔ ставит куку | ✔ |
| 10 | POST | `/api/vibration_isolator_users/logout` | — | ✔ 🔒 |
| | GET | `/api/vibration_isolator_users/me` | 401 | ✔ 🔒 |

В Swagger без авторизации доступно только чтение (методы без замка), с авторизацией — методы создателя (🔒).

## Соответствие NestJS → FastAPI

| NestJS (методичка) | FastAPI (этот проект) |
|---|---|
| `SessionService` (ioredis) | `modules/vibration_isolator_session/vibration_isolator_session_service.py` (redis-py) |
| `UserService` | `modules/vibration_isolator_user/vibration_isolator_user_service.py` |
| `AuthService` | `modules/vibration_isolator_auth/vibration_isolator_auth_service.py` |
| `AuthController` + `res.cookie(...)` | `modules/vibration_isolator_auth/vibration_isolator_auth_controller.py` (`response.set_cookie`) |
| `SessionGuard` + `@UseGuards` | `modules/vibration_isolator_auth/vibration_isolator_session_guard.py` (`Depends`) |
| `@ApiOperation`, `@ApiResponse` | `summary=`, `description=`, `responses=` у маршрутов |
| Swagger `.addCookieAuth('sessionId')` | `APIKeyCookie` → замок 🔒 у методов создателя |
| `cookie-parser` | встроено: `request.cookies` |

## Учётная запись
**moderator@vibration.ru / 123** (id = 1, создатель 5 исходных виброизоляторов). Новые — через `register`.

## Запуск
```bash
docker-compose up -d              # PostgreSQL + Adminer + Redis (порт 56379)
alembic upgrade head              # до 0005
python main.py                    # Swagger: http://127.0.0.1:8001/docs
docker exec -it vibration_isolator_redis redis-cli   # KEYS vibration_isolator_session:*  → GET <ключ>
```
Postman: импорт `postman/vibration_isolator_lr4.postman_collection.json`, значение куки из браузера
(DevTools → Application → Cookies) вставить в переменную коллекции `vibration_isolator_session_id`.

Диаграммы: `uml/vibration_isolator_lr4.mdj` (StarUML: диаграмма классов + sequence-диаграмма, у сообщений
`signature` = методы доменов из диаграммы классов), PDF/PNG рядом.

# Архитектура

## Контекст

React-клиент обращается к FastAPI JSON API. В production/Compose запросы `/api/` проксируются Nginx к backend. Backend использует PostgreSQL для структурированных данных, MinIO для файловых объектов и внешний OpenWeather API для погодных данных.

Исходник диаграммы: [`diagrams/system-context.mmd`](./diagrams/system-context.mmd).

## Компоненты

| Компонент | Ответственность | Реализация |
|---|---|---|
| Web UI | Страницы, формы, сессия пользователя и навигация | `frontend/src/` |
| API client | HTTP-вызовы backend | `frontend/src/api/` |
| API application | Маршруты, валидация, авторизация и бизнес-операции | `backend/app/api/`, `backend/app/main.py` |
| Схемы | Контракты входных и выходных данных | `backend/app/schemas/` |
| Сервисы | Бизнес-логика и адаптеры внешних систем | `backend/app/services/` |
| Persistence | Асинхронный SQLAlchemy, ORM-модели, подключение | `backend/app/db/` |
| PostgreSQL | Пользователи, роли, кружки, связи, расписания и метаданные | Compose service `postgres` |
| MinIO | Двоичные файлы и изображения | Compose service `minio` |
| Nginx | Статические файлы и reverse proxy `/api/` | `frontend/nginx.conf` |

## Поток запроса

1. Клиент загружает SPA через Nginx и вызывает API.
2. Nginx проксирует `/api/...` к FastAPI backend.
3. Endpoint проверяет данные и права, вызывает service/ORM.
4. SQLAlchemy взаимодействует с PostgreSQL; файловый сервис — с MinIO; погодный сервис — с внешним API.
5. Backend сериализует результат в JSON-ответ.

## Данные и конфигурация

Основные таблицы SQLAlchemy описаны в `backend/app/db/models.py`: `User`, `Club`, `ClubCategory`, `ClubMembership`, `Schedule`, `Attendance`, `RefreshToken`, `ClubFile`, `Announcement`, `AnnouncementLike`. Объекты файлов лежат в MinIO, тогда как `ClubFile` хранит владельца, MIME type, размер и object key.

Конфигурация backend читается из переменных окружения и `.env` через Pydantic Settings (`backend/app/core/config.py`). Конфигурация локального Compose предоставлена в `backend/.env.example`. Frontend получает API base URL через `VITE_API_BASE_URL` при сборке; Nginx задаёт runtime reverse proxy.

## Архитектурные решения и ограничения

- Backend/frontend разделены на самостоятельные приложения в одном репозитории.
- API организован по предметным областям в отдельных routers.
- Данные хранятся в PostgreSQL; файловое содержимое вынесено в объектное хранилище.
- В проекте пока нет отдельных зафиксированных ADR и версионируемых миграций Alembic. Решения по их введению оставить для обсуждения в последующих работах.

## CR-1: очередь ожидания

Схема показывает действующий путь записи и места, которые придётся расширить для предложения CR-1. Текущий отказ при полной вместимости остаётся поведением версии, проверяемой в ЛР-5; пунктиром отмечено будущее изменение.

```mermaid
sequenceDiagram
    actor Student as Студент
    participant UI as ClubPage.tsx
    participant Client as frontend/src/api/clubs.ts
    participant API as backend/app/api/clubs.py
    participant DB as PostgreSQL
    Student->>UI: Нажать «Записаться»
    UI->>Client: joinClub(clubId)
    Client->>API: POST /clubs/{club_id}/join
    API->>DB: Прочитать кружок, членство и число участников
    alt Кружок заполнен — текущее поведение
        API-->>Client: HTTP 400 «Кружок переполнен»
        Client-->>UI: Ошибка записи
        UI-->>Student: Показать ошибку
        Note over API,DB: ClubMembership не изменяется
    else Есть место
        API->>DB: Создать ClubMembership
        API-->>UI: Успех
    end
    Note over Client,DB: Будущая версия CR-1: очередь, позиция и атомарное продвижение ожидающего
```

**Файлы текущего пути:** кнопка и обработчик [`ClubPage.tsx`](../frontend/src/pages/Club/ClubPage.tsx), вызов [`joinClub`](../frontend/src/api/clubs.ts), endpoint [`join_club`](../backend/app/api/clubs.py), модель [`ClubMembership`](../backend/app/db/models.py).

**Изменения для будущей версии CR-1:** отдельная модель и таблица очереди в `backend/app/db/models.py` и схема/миграция; обновление join/leave и транзакционного продвижения в `backend/app/api/clubs.py`; представление ожидания и позиции в API-схемах, `frontend/src/api/clubs.ts`, `ClubPage.tsx` и профиле; обновление контракта и интеграционных тестов.

# Тестирование и приёмка ЛР6

Спецификация: [FR и US](01-requirements.md). Обязательные требования: FR-1, FR-2, FR-3, FR-4, FR-5, FR-7.

08.12.2026, Windows, Docker Desktop: `docker compose config --quiet` — код 0; `docker compose run --build --rm -T tests` — **14 passed, 1 warning**, код 0. Предупреждение Pydantic: устаревший class Config.

Все пути тестов ниже относительно backend/tests/integration. Полный suite выполняется общей командой выше. Для отдельного теста: `docker compose run --build --rm -T tests tests/integration/test_release_acceptance.py::test_release_club_lifecycle`. Fixtures создают SQLite in-memory для каждого теста, рабочая БД не затрагивается. В lifecycle/roles тестах пользователь подставляется dependency override; реальные регистрация, вход и отзыв refresh проверяются отдельно.

| Требование / сценарий / роль | Исходные данные и действие | Ожидаемый результат | Фактический результат |
|---|---|---|---|
| FR-1 / US-1 / посетитель | test_release_acceptance.py::test_release_club_lifecycle: Release Robotics, категория Science; поиск Robotics + Science + открытый набор; поиск Missing; карточка | Найден 1 кружок, по Missing — 0; карточка показывает описание, категорию, вместимость и расписание | Тест прошёл: выборки 1/0, описание Updated и аудитория 101 |
| FR-2 / US-2 / посетитель | test_auth_and_external_endpoints.py::test_health_and_auth_register_login_flow: регистрация student1/pass123, неверный и верный вход, /auth/me | Роль student, неверный вход 401, верный выдаёт токены, me возвращает логин | Тест прошёл |
| FR-2 / US-2 / посетитель | test_auth_and_external_endpoints.py::test_register_validation_errors: пароль x, подтверждение y; затем форма без полей | 400 и 422 | Тест прошёл: оба отказа |
| FR-2 / US-2 / пользователь | test_release_acceptance.py::test_release_logout_revokes_refresh: release_login/ClubPass123, login, logout, refresh тем же токеном | Выход 200, обновление отозванным refresh — 401 | Тест прошёл: 200/401 |
| FR-3 / US-3 / студент | test_release_acceptance.py::test_release_club_lifecycle: запись, повторная запись, профиль, отписка, профиль | 200, повтор 400, членство появляется и исчезает | Тест прошёл, профиль проверен до/после |
| FR-3 / US-3 / студент | Тот же тест: закрыть набор и записаться | 400, членство не создано | Тест прошёл, current_students=0 |
| FR-3 / US-3 / студент, регрессия ЛР5 | test_clubs_endpoints.py::test_join_club_rejects_new_student_when_full: вместимость 1, уже 1 участник, записать другого | 400 «Кружок переполнен», одно членство, кандидат отсутствует | Тест прошёл, проверена БД |
| FR-4 / US-4 / преподаватель | test_release_acceptance.py::test_release_club_lifecycle: создать кружок, изменить описание, добавить Monday/15:00/101, прочитать карточку, удалить занятие; чужой преподаватель меняет кружок | Изменения сохранены, расписание видно, удаление 200, чужое изменение 403 | Тест прошёл: Updated, аудитория 101, запрет 403 |
| FR-5 / US-5 / преподаватель | Тот же тест: список участников, отметка студента по занятию на 2026-12-08, повторное чтение; чужой преподаватель отмечает | Участник виден, отметка сохранена; чужая операция 403 | Тест прошёл, student_ids содержит отмеченного студента |
| FR-7 / US-7 / администратор | test_admin_categories.py::test_admin_category_crud_and_rename_updates_clubs: создать, переименовать используемую категорию, изменить порядок, удалить свободную, сортировать с удалённым ID | Имя меняется в кружке, порядок сохраняется, удаление 204, устаревший ID — 400 | Тест прошёл; исправлен прежний неверный ожидаемый успех для удалённого ID |
| FR-7 / US-7 / администратор | test_release_acceptance.py::test_release_admin_roles_and_category_validation: Robotics дважды и «Все», student → teacher, профиль преподавателя, админский список | 201/409/400; новая роль применяется, профиль 200, админский список 403 | Тест прошёл |

## Остальные проверки

Frontend: `cd frontend`, `npm ci`, `npm test`. Дополнительная проверка ЛР4 — `npm run build` (TypeScript + Vite), также выполняется при сборке app. E2E: `npm run test:e2e`, требует приложения и браузера Playwright. Успех backend suite не подтверждает frontend tests или E2E.

Smoke: `./scripts/check-health.ps1`. Ручные шаги для интерфейса всех обязательных FR и подготовки данных: [демонстрация](05-deployment.md#демонстрационные-данные). Кроссбраузерность NFR-1 и нагрузка NFR-2 требуют отдельных проверок.

## CI и выпуск

Workflow .github/workflows/ci-cd.yml проверяет Compose и выполняет полный backend suite той же командой, что локально. Ненулевой код pytest завершает job ошибкой. Дополнительный frontend-build сохранён. Итоговый протокол: [06-release.md](06-release.md).

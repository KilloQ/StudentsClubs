# Тестирование

## Тестовые уровни и команды

| Уровень | Где находится | Команда |
|---|---|---|
| Backend integration (club API) | `backend/tests/integration/test_clubs_endpoints.py` | `cd backend; python -m pytest tests/integration/test_clubs_endpoints.py -q` |
| Backend integration | `backend/tests/integration/` | `cd backend; python -m pytest -m integration -q` |
| Frontend unit/integration | `frontend/src/**/*.test.ts(x)` | `cd frontend; npm ci; npm test` |
| E2E | `frontend/e2e/` | `cd frontend; npm run test:e2e` |
| Lint | Frontend | `cd frontend; npm run lint` |
| Types/build | Frontend | `cd frontend; npm run build` |
| Smoke check | UI, API health и каталог через прокси | Из корня: `.\scripts\check-health.ps1` |

Backend-тесты используют pytest/pytest-asyncio и SQLite in-memory fixture из `backend/tests/conftest.py`. Frontend unit/integration проверки выполняются Vitest и Testing Library. E2E использует Playwright и требует работающего приложения и установленного browser binary.

Для локального запуска тестов установите Python 3.12 dependencies командой `python -m pip install -r backend/requirements.txt`; frontend dependencies — командой `npm ci` из `frontend/`. При использовании Docker зависимости backend уже установлены в контейнере.

Результаты локальной проверки 2026-10-27:

- Backend suite в контейнере: **13 passed, 1 failed**. Падающий тест `test_admin_category_crud_and_rename_updates_clubs` сначала удаляет новую категорию, затем включает её ID в запрос reorder и ожидает успех. Endpoint отвечает HTTP 400, поскольку переданный набор ID не равен множеству существующих категорий. Требуется исправить сценарий теста или отдельно согласовать другое поведение API.
- Frontend tests: **11 passed, 1 failed**. `LandingPage.integration.test.tsx` падает, потому что `LandingPage` вызывает `useAuth` вне `AuthProvider`.
- ESLint: **не проходит**, три ошибки `@typescript-eslint/no-unused-vars` в `frontend/src/shared/components/Logo/Logo.tsx` и предупреждение о зависимости `loadAll` в `AdminProfilePage.tsx`.
- Frontend build/type check: **успешен** (`tsc -b` + Vite). Vite предупреждает о ссылках на шрифты, не разрешённых при build-time.
- Smoke-check: все три endpoint возвращают HTTP 200.
- E2E в этой проверке не запускались.

Во время `npm ci` npm сообщил о 22 advisory findings (1 low, 4 moderate, 15 high, 2 critical). Они не triaged в рамках этой проверки; перед релизом следует выполнить и рассмотреть `npm audit`.

## Проверка запуска

Протокол локальной проверки 2026-10-27: автор запустил проект в Docker Desktop на Windows; backend health endpoint и frontend вернули HTTP 200. Скрипт `scripts/check-health.ps1` проверяет дополнительно публичный каталог через Nginx proxy. Это не независимая проверка на чужой машине или чистой VM; такой повторный запуск и фиксация проверяющего остаются необходимыми.

## CI

Workflow `.github/workflows/ci-cd.yml` запускается для pull request в `main` при открытии, повторном открытии и добавлении коммитов. Он устанавливает backend dependencies и проверяет API кружков (`python -m pytest tests/integration/test_clubs_endpoints.py -q`), затем устанавливает frontend dependencies и проверяет production build (`npm run build`). Оба job обязательны для deploy, который запускается только при push в `main`.

## Рекомендуемый критерий завершения

- Backend unit/integration и frontend tests проходят.
- `npm run lint` и `npm run build` завершаются успешно.
- Smoke check возвращает HTTP 200 для всех трёх проверок.
- E2E критического пользовательского сценария проходит на чистой базе.
- Для выпуска зафиксированы дата, ОС, автор проверки и результаты команд.

## Проверка свойства FR-3 для CR-1

- **Проверяемая версия:** исходный код коммита `685caf4` (ветка `lab-4` до изменений ЛР-5); изменение теста только делает проверку ограничения вместимости точнее и не меняет приложение.
- **Требование:** [FR-3 и US-3](./01-requirements.md#fr-3--запись-на-кружок-и-отписка-fr-3-ключевой).
**Код:** обработчик [`join_club`](../backend/app/api/clubs.py); тест [`test_join_club_rejects_new_student_when_full`](../backend/tests/integration/test_clubs_endpoints.py).

- **Начальное состояние:** набор открыт; `max_students=1`; в кружке уже есть один участник; кандидат — другой студент без членства.
- **Действие:** кандидат вызывает `POST /clubs/{club_id}/join` через API test client.
- **Признак успеха:** ответ HTTP 400 с `{"detail":"Кружок переполнен"}`; после запроса в кружке остаётся ровно одно членство, кандидат не добавлен.
- **Команда:** `docker compose run --rm --entrypoint python backend -m pytest tests/integration/test_clubs_endpoints.py::test_join_club_rejects_new_student_when_full -q`.
- **Ожидаемо:** тест проходит; заполненность не превышена и отказ не изменяет данные.
- **Наблюдение:** целевой тест — `1 passed`; весь `tests/integration/test_clubs_endpoints.py` — `5 passed, 1 warning`. Предупреждение — существующая deprecation-настройка Pydantic в `app/core/config.py`.
- **Вывод:** проверенное свойство выполняется в коде `685caf4`; предложение CR-1 относится к будущей версии и не меняет текущий критерий FR-3.

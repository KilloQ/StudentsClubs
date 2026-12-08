# Протокол выпуска ЛР6

Дата: 08.12.2026. Среда: Windows, Docker Engine 29.3.1. Исходная main: 5892083 (Merge PR #11, ЛР5), рабочая ветка lab-6.

## Выполнено

- Compose config: код 0.
- Контейнерные автотесты: 14 passed, 1 warning, код 0. Включены все обязательные FR и регрессия переполненного кружка из ЛР5.
- Production frontend (TypeScript + Vite) и backend собраны Docker из исходников.
- Приложение запущено через Compose. Из-за занятого 8000 использованы API_PORT=18000, APP_PORT=18080, S3_PORT=19000.
- HTTP 200: http://localhost:18080/, http://localhost:18000/health/, http://localhost:18080/api/clubs/.
- На реальной PostgreSQL через HTTP: вход teacher, создание кружка «ЛР6 Демонстрация», регистрация нового студента, вход, запись, чтение профиля, отписка — успешно. Демо-кружок сохранён в каталоге.

Автотесты проверяют API; ручной обход всех экранов, кроссбраузерность и нагрузка не выполнены. Подробная таблица: [04-testing.md](04-testing.md). Команды демонстрации: [05-deployment.md](05-deployment.md).

## Оформление на GitHub

Не подтверждены: созданный PR, успешный GitHub CI, слияние в main, итоговый merge SHA и тег lab-6. Эти результаты нельзя подменять локальными проверками. Тег следует ставить после CI и повторной проверки merge-коммита по инструкции 05-deployment.md.

## Проверка чистого клона

Создан отдельный каталог StudentsClubs-lab6-check через git clone --no-hardlinks, выполнен git switch --detach fac669d. `docker compose config --quiet` — код 0. `docker compose run --build --rm -T tests` — 14 passed, 1 warning, код 0 (1.87s). Отдельный Compose project использует собственные volumes, API_PORT=28000, APP_PORT=28080, S3_PORT=29000.

Отправка ветки на GitHub остановлена автоматической проверкой разрешений: требуется явное подтверждение пользователя для destination github.com/KilloQ/StudentsClubs. PR и тег не опубликованы. Готовый текст PR: 07-pull-request.md.

Штатный запуск в чистом клоне fac669d успешен: UI на 28080, API health на 28000 и каталог через Nginx вернули HTTP 200. Временные контейнеры чистого клона остановлены docker compose down. Основной экземпляр на 18080 оставлен запущенным.

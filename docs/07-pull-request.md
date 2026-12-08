# ЛР6: контейнерный выпуск и демонстрация Student Clubs

Добавлены сервисы app и tests в едином docker-compose.yaml. Приложение собирается из исходников и запускает PostgreSQL, MinIO, backend и frontend; обязательный локальный .env больше не требуется. Тесты работают с отдельной SQLite in-memory и передают код завершения pytest в Compose и CI.

Добавлена таблица приёмки всех обязательных FR-1/2/3/4/5/7, проверки жизненного цикла кружка, посещаемости, ролей и выхода. Исправлен тест сортировки категорий с удалённым ID. Регрессия ЛР5 сохранена. Дополнительная проверка ЛР4 — frontend production build — сохранена.

- Инструкция: [docs/05-deployment.md](../docs/05-deployment.md)
- Таблица приёмки: [docs/04-testing.md](../docs/04-testing.md)
- Протокол: [docs/06-release.md](../docs/06-release.md)

Проверено: Compose config; 14 passed через docker compose run --build --rm -T tests; сборка app (TypeScript + Vite); HTTP 200 для UI, API health и каталога; реальный сценарий регистрации/входа/записи/профиля/отписки на PostgreSQL. В чистом клоне fac669d повторно 14 passed.

Перед слиянием: дождаться зелёного CI, проверить diff. После слияния: повторить оба режима на merge SHA, поставить lab-6 и записать SHA, CI URL и результаты в комментарии.

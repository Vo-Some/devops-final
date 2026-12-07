# Notes API — фінальний проєкт «Вступ до DevOps»

Автор: **Соловей Володимир**, група МФ-31 · Практична робота №15

Простий REST-сервіс нотаток на Python (Flask + gunicorn), підготовлений до «дорослого» життя:
відтворювана збірка в Docker, автоматична перевірка в CI перед випуском і структуровані логи для спостереження.

```
код → pytest → docker build (multi-stage) → smoke-тест "/ = 200" → Trivy → працюючий контейнер з JSON-логами
```

## Швидкий старт

Потрібен лише Docker:

```bash
docker compose up -d --build      # зібрати образ і запустити сервіс на http://localhost:8000
docker compose logs -f notes-api  # дивитись структуровані логи
```

Перевірка:

```bash
curl http://localhost:8000/                                   # {"service":"notes-api","version":"1.0.0",...}
curl -X POST http://localhost:8000/api/notes -H "Content-Type: application/json" -d '{"text":"hello"}'
curl http://localhost:8000/api/notes
curl http://localhost:8000/api/crash                          # навмисна помилка → запис рівня ERROR у логах
```

Запуск тестів без Docker: `pip install -r requirements-dev.txt && pytest -v`

## Ендпоінти

| Метод | Шлях | Опис |
|---|---|---|
| GET | `/` | інформація про сервіс і версію (smoke-тест у CI) |
| GET | `/health` | перевірка стану (використовує `HEALTHCHECK` у Dockerfile) |
| GET | `/api/notes` | список нотаток |
| POST | `/api/notes` | створити нотатку `{"text": "..."}` (порожній текст → 400) |
| GET | `/api/crash` | демонстраційна помилка 500 |

## Що де лежить

| Файл | Призначення |
|---|---|
| `app/main.py` | застосунок; кожен запит логується з методом, шляхом, статусом і часом виконання |
| `app/logging_setup.py` | JSON-форматер логів (рівні INFO / WARNING / ERROR) |
| `tests/test_app.py` | 5 pytest-тестів (у т.ч. «/ повертає 200») |
| `Dockerfile` | multi-stage збірка: builder (`python:3.12`) → runtime (`python:3.12-slim`), non-root користувач, HEALTHCHECK |
| `Dockerfile.single` | однорівнева збірка — лише для порівняння розміру |
| `docker-compose.yml` | запуск однією командою, ротація логів |
| `.github/workflows/ci.yml` | CI: pytest → build → smoke-тест → Trivy |

## CI (GitHub Actions)

При кожному push у `main` (і на pull request):

1. **test** — встановлює залежності й запускає `pytest -v`; якщо хоч один тест падає, далі нічого не йде.
2. **build** (`needs: test`) — збирає образ, піднімає контейнер і перевіряє, що `GET /` повертає **200**
   (до 20 спроб; інакше job падає з виводом логів), показує JSON-логи контейнера,
   потім сканує образ **Trivy** і падає, якщо є CRITICAL-вразливості, для яких уже існує виправлення.

## Моніторинг / спостережуваність

Застосунок пише в stdout по одному JSON-обʼєкту на рядок — їх можна читати через `docker logs`, фільтрувати
за `level` або віддати в Loki/ELK без додаткового парсингу:

```json
{"time": "2026-12-07T18:55:19+00:00", "level": "INFO", "logger": "notes", "msg": "request", "method": "GET", "path": "/", "status": 200, "duration_ms": 0.87}
{"time": "2026-12-07T18:55:19+00:00", "level": "ERROR", "logger": "notes", "msg": "unhandled exception", "path": "/api/crash", "error": "RuntimeError: demo failure"}
```

## Бонуси

- **Multi-stage build**: `notes-api:single` (python:3.12) — **1.64 GB**, `notes-api:multi` (python:3.12-slim + venv) — **205 MB**, тобто приблизно у 8 разів менше.
- **Trivy** — окремий крок CI, що блокує реліз із критичними вразливостями.

## Що б я зробив інакше, маючи більше часу

- Зберігав би нотатки в PostgreSQL (окремий сервіс у compose) замість памʼяті процесу.
- Додав би `/metrics` (prometheus-client) і дашборд Grafana з кількістю запитів і помилок.
- Публікував би образ у GHCR і розгортав у Kubernetes (Deployment + ConfigMap/Secret) автоматично після CI.

## AI Usage (Декларування використання AI)

Під час роботи використовувався **Claude (Anthropic)** як допоміжний інструмент:
- згенерувати каркас Flask-застосунку, JSON-форматер логів і pytest-тести;
- написати multi-stage Dockerfile, docker-compose.yml і GitHub Actions workflow зі smoke-тестом і Trivy;
- скласти цей README.

Усі файли я переглянув, запускав локально (тести, `docker compose up`, Trivy) і можу пояснити кожен рядок.
Секретів (паролів, токенів) у репозиторії немає.

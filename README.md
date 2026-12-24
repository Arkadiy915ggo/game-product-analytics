# Game Product Analytics

MVP-платформа для продуктовой аналитики игр из Steam.

Сейчас умеет:

- искать игру в Steam по названию;
- выгружать Steam-отзывы по `app_id`, датам и языку;
- прогонять отзывы через LLM для продуктового анализа (OpenAI-compatible API, OpenCode или Ollama);
- работать без LLM-ключа через простой fallback-анализ по тональности и ключевым словам;
- запускаться как HTTP API или CLI-скрипт.

## Направление развития

Рабочая концепция тулсета, практики исследования рынка Steam, предлагаемые этапы развития и подход к PM-портфолио описаны в [PRODUCT_DIRECTION.md](PRODUCT_DIRECTION.md).

## Работа с агентом

Правила работы с репозиторием описаны в [AGENTS.md](AGENTS.md).
Для проектирования сценариев и экранов в OpenCode доступен проектный навык
[`product-design`](.opencode/skills/product-design/SKILL.md) с
[шаблоном дизайн-брифа](.opencode/skills/product-design/templates/design-brief.md).

Пример запроса: «Используй product-design и подготовь дизайн-бриф анализа отзывов
одной игры. Сохрани в docs/design/single-game-analysis.md и отметь необходимые
расширения API». После добавления навыка перезапусти OpenCode, чтобы он его обнаружил.

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

LLM необязателен. Если нужен глубокий разбор отзывов, заполни `.env`.
Можно использовать OpenAI-compatible API, OpenCode Inference API или локальный Ollama.

```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:27b
```

Если хочешь OpenAI-compatible endpoint, оставь `LLM_PROVIDER=openai` и укажи `OPENAI_API_KEY`.

### OpenCode AI

Модели OpenCode доступны через OpenAI-compatible inference API. Создай personal API key
в [OpenCode Console](https://opencode.ai/console) и заполни `.env`:

```bash
LLM_PROVIDER=opencode
OPENCODE_API_KEY=...
OPENCODE_MODEL=glm-5.3-flash
```

Базовый URL по умолчанию — `https://opencode.ai/inference/go/openai/v1`: он использует
подписку OpenCode Go (для `glm-5.3-flash` — около $60 месячного лимита). Без подписки Go
укажи `https://opencode.ai/inference/openai/v1` — оплата пойдёт с pay-as-you-go баланса.

Free-модели OpenCode доступны только внутри самого OpenCode — внешний клиент получает 403
даже с ключом, поэтому используй платные модели вроде `glm-5.3-flash`. Другие подходящие
модели: `deepseek-v4.1-flash`, `minimax-m3.1-flash`.

### Локальный Ollama

```bash
ollama pull gemma3:27b
ollama serve
```

Для твоего компьютера `gemma3:27b` должен подойти, если память позволяет.

## Запуск API

```bash
uvicorn game_product_analytics.main:app --reload
```

Проверка:

```bash
curl http://127.0.0.1:8000/health
```

Поиск игры:

```bash
curl 'http://127.0.0.1:8000/steam/search?query=Dota%202&limit=5'
```

Анализ отзывов:

```bash
curl -X POST http://127.0.0.1:8000/analysis/reviews \
  -H 'Content-Type: application/json' \
  -d '{
    "game_query": "Dota 2",
    "start_date": "2026-06-01",
    "end_date": "2026-07-01",
    "max_reviews": 100,
    "language": "all"
  }'
```

Если `app_id` уже известен, можно не делать поиск:

```json
{
  "app_id": 570,
  "start_date": "2026-06-01",
  "end_date": "2026-07-01",
  "max_reviews": 100,
  "language": "all"
}
```

## Запуск как скрипт

```bash
python scripts/analyze_reviews.py "Dota 2" --start-date 2026-06-01 --end-date 2026-07-01 --max-reviews 100
```

Или через установленный entrypoint:

```bash
game-analytics "Dota 2" --start-date 2026-06-01 --end-date 2026-07-01 --max-reviews 100
```

Провайдер и модель LLM можно переопределить флагами, не меняя `.env`:

```bash
game-analytics "Dota 2" --provider opencode --model glm-5.3-flash
```

## Что возвращает анализ

Ответ содержит:

- найденную игру и `app_id`;
- период выгрузки;
- количество найденных отзывов;
- sentiment breakdown по Steam thumbs up/down;
- краткое резюме;
- что игрокам нравится;
- основные боли;
- feature requests;
- упоминания монетизации;
- технические проблемы;
- заметные цитаты.

## Ограничения MVP

- Отзывы собираются через официальный Web API `IUserReviewsService/GetAppReviews` (без ключа, с общим anonymous rate limit; при 429 запросы останавливаются).
- При указании обеих дат период фильтруется на стороне Steam (`date_range_start`/`date_range_end`); клиентская проверка timestamp в UTC сохраняется как защита.
- Для больших периодов и популярных игр нужно добавить очередь задач и хранение сырых отзывов в БД.
- Fallback-анализ нужен только если LLM недоступна или вернула невалидный JSON.
- Защита уменьшает риск лимитов, но не дает 100% гарантии от внешних ограничений Steam.

## Защита от лимитов

- локальный кэш поиска, отзывов и финального анализа на диске;
- минимальный интервал между Steam-запросами;
- пауза между страницами отзывов;
- retry только на временные ошибки и 5xx;
- cooldown после 429/403, чтобы не долбить Steam повторно;
- ограничение `max_reviews` по умолчанию до 100 и максимум до 500.

## Следующие шаги

- Добавить БД для игр, выгрузок и результатов анализа.
- Добавить фоновые jobs для долгих выгрузок.
- Сделать UI с поиском игры, выбором периода и отчетом.
- Добавить сравнение периодов: до/после патча, релиза DLC или изменения цены.
- Добавить кластеризацию тем отзывов и тренды по времени.

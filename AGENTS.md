# Project agent contract

The shared workflow and its safety rules are defined below. Preserve the implementation conventions documented in this file when changing code.

## Project workflow

The shared vault is `game-product-analytics/`. Start with `game-product-analytics/00 Home.md` and `90 Workflow/Working Agreement.md` when changing the delivery workflow.

Use English for new skills, design, tasks, handoffs and implementation documentation. Respond in the user's current language unless requested otherwise. Preserve existing Russian documents and the root README unless a task explicitly requests changes.

## Keep research project-agnostic

Game Product Analytics is a reusable tool. Treat each game development project as a private use case, supplied through local study data or configuration. Keep private project names, links, notes, and assumptions out of the shared repository, including code, prompts, defaults, fixtures, documentation, and task IDs. Use neutral examples in shared files.

The same code and workflows must support a different study by changing its inputs alone. Accept the study question, game list, and criteria as study inputs; avoid project-specific branches, defaults, or schema fields.

## Focus sessions

Load `.agents/skills/focus-session/SKILL.md` when starting, resuming or handing off a Kanban task. Use your client's skill loader or read the file directly. A natural-language request is sufficient; client-specific commands are optional. The board is `game-product-analytics/20 Delivery/Backlog.md`.

During an active focus session, work on one task only. Review retains focus until PR merge. Ask before unrelated work even if the user suggests it; an explicit scope-change approval is required. Record approved changes and a resumable handoff. Do not silently start the next card.

## Git and GitHub

Before any Git/GitHub operation, load `.agents/skills/git-workflow/SKILL.md` if it is not already loaded. Read-only inspection may proceed. Every writing command requires separate approval of that exact command, target and intent. This includes fetch, switch, stage, commit, push, PR changes and merge. A previous session's approval is not reusable.

Never use force flags (including short or combined forms), rewrite history, bypass hooks/checks, discard user work or directly modify `.git`. Do not commit or push directly on `main`; feature changes reach `main` through an approved PR merge.

Commit subjects: `<feature> | <task-related subject>`. Branches: `feature/<feature>-<detail>`. Include the task ID in commit bodies and PR descriptions. Stage only reviewed, explicit paths; never stage generated Docs Bridge mirrors, secrets or machine-local plugin state.

## Portable context and documentation

Keep accepted decisions, current plan/status, session outputs and temporary scratch in `game-product-analytics/30 Agents/<feature>/`. Record actual validation results and the next action before stopping. Cross-computer continuation requires an approved commit and push; do not claim dirty files are shared.

Keep implementation docs beside their owning feature code outside the vault. `game-product-analytics/doc/` is a machine-local Docs Bridge mirror; edit original docs and never commit the mirror or plugin `data.json`.

Run `python3 scripts/check_workflow.py --core-only` after changing shared workflow state or structure (use your local Python 3 executable). It is read-only. Run without `--core-only` to also validate the optional OpenCode adapter. These checks do not prove live Obsidian rendering, agent behavior, GitHub authentication or remote branch protection.

## Client independence

`AGENTS.md`, `.agents/skills/` and the vault notes are the shared workflow. No OpenCode command, plugin, MCP connection or session ID is required to continue a task. Read `docs/workflow/agent-clients.md` for Codex, Zed and OpenCode discovery/invocation notes. Keep one canonical skill copy; do not fork client-specific versions of its rules.

Native permission enforcement belongs to the executing client. `opencode.json` does not configure Codex or Zed. The approval/force contract still applies when reading skills manually, but Markdown instructions are not a command sandbox. Do not auto-approve writes or reuse another client's prior approvals.

## Инструкции для агента

## Контекст проекта

Game Product Analytics — Python-инструмент для продуктового анализа Steam-отзывов.
Текущий MVP ищет игру, загружает отзывы, анализирует их через LLM или keyword-based
fallback и возвращает результат через HTTP API либо CLI с Markdown-отчётом.

Перед работой прочитай:
- `README.md` — запуск, реализованные возможности и ограничения.
- `PRODUCT_DIRECTION.md` — рабочая концепция, методика исследования и предлагаемые этапы.
- `pyproject.toml` и `.env.example` — зависимости и доступные настройки.

Продуктовая концепция не является утверждённым roadmap или описанием реализации.
Исследования, сравнение группы игр, поиск по механикам и журнал решений пока
описаны как направление развития. Фронтенда, БД и фоновой очереди в репозитории нет.
Проверяй актуальное состояние кода, прежде чем опираться на этот обзор.

## Проектные навыки

Общие навыки `focus-session` и `git-workflow` находятся в `.agents/skills/` и
используются согласно контракту выше. Для проектирования пользовательских сценариев,
экранов и дизайн-брифов используй навык `product-design`:
`.opencode/skills/product-design/SKILL.md`.
В нём есть процесс проверки возможностей API и шаблон дизайн-брифа.
Загружай навык по соответствующей задаче, а не для любого изменения проекта.

## Карта кода

Исходники находятся в `src/game_product_analytics/`:
- `main.py` — FastAPI, маршруты и преобразование ошибок в HTTP-ответы.
- `schemas.py` — Pydantic-модели запросов, отзывов и результатов.
- `pipeline.py` — поиск, загрузка, анализ и кэширование итогового результата.
- `steam.py` — Steam-клиент, пагинация, фильтры, retries и cooldown.
- `llm.py` — OpenAI-compatible API, Ollama, подготовка промпта и fallback.
- `config.py` — загрузка настроек из окружения.
- `cache.py` — дисковый JSON-кэш с TTL.
- `cli.py` и `report.py` — CLI и сохранение Markdown-отчётов.

`scripts/analyze_reviews.py` — тонкая обёртка над CLI. Не дублируй в ней логику.

## Окружение и запуск

Нужен Python 3.11+. Используй виртуальное окружение проекта. На Linux команда
`python` может отсутствовать до активации окружения; для его создания используй `python3`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
cp .env.example .env
```

Копируй шаблон `.env` только при отсутствии существующего файла.

```bash
# HTTP API; схема и интерактивная документация: /openapi.json и /docs
python -m uvicorn game_product_analytics.main:app --reload

# Справка CLI, без обращения к Steam и LLM
game-analytics --help
```

Не предполагай, что Ollama, модель или API-ключ доступны. В режиме `auto` при
отсутствии OpenAI-ключа выбирается Ollama; ошибка LLM приводит к fallback-анализу.

## Правила изменений

- Общайся с пользователем и веди проектную документацию на русском.
  Имена в коде сохраняй на английском, следуй стилю соседних модулей.
- Сначала проверь `git status` и относящийся к задаче код. Сохраняй чужие изменения.
- Делай изменения в рамках задачи; не добавляй инфраструктуру, зависимости
  или крупный рефакторинг без необходимости.
- Сохраняй разделение HTTP, CLI и общей логики pipeline. Используй существующие
  Pydantic-модели, async I/O и механизм настроек.
- При изменении API, CLI или поведения обновляй `README.md`; при добавлении
  настроек обновляй `.env.example`. Новые продуктовые решения отражай в
  `PRODUCT_DIRECTION.md`, различая предложения и согласованные решения.
- Не коммить `.env`, ключи, локальное окружение, кэш и сгенерированные отчёты.
- Коммиты, push и изменения Git config выполняй только по явному запросу пользователя.

## Особенности данных и интеграций

- Сохраняй кэширование, паузы, retries и cooldown Steam. Не выполняй массовые
  выгрузки или платные LLM-запросы ради обычной проверки кода; предпочитай моки.
- Сборщик использует официальный `IUserReviewsService/GetAppReviews` (`api.steampowered.com`),
  без API-ключа. Старый `/appreviews` отключён Steam 22.10.2026.
- Даты запроса включительные, обработка timestamp выполняется в UTC.
- HTTP/CLI-запрос ограничивает выгрузку 500 отзывами, значение по умолчанию — 100.
  В LLM передаётся максимум 80 отзывов, тексты сокращаются. Не выдавай размер
  выгрузки за количество отзывов, реально переданных LLM.
- Sentiment считается по Steam thumbs up/down, а не определяется LLM.
  Fallback использует преимущественно английские ключевые слова.
- Текущий API возвращает темы и цитаты строками, без связей с исходными отзывами.
  Не изображай отсутствующие ссылки, частоты тем или подтверждения как реальные данные.
- Для новых аналитических функций сохраняй происхождение данных и отделяй
  наблюдения, интерпретации и гипотезы. Доли внутри выборки отзывов не равны
  долям всей аудитории; оценки продаж не равны фактическим продажам.

## Проверка результата

В репозитории пока нет тестового набора, CI и настроенных линтера или type checker.
Не заявляй об их прохождении. Подбирай проверки под изменение:
- Для документации: проверь пути, ссылки и `git diff --check`.
- Для Python: проверь синтаксис, затем импорт затронутых модулей в установленном
  окружении. Эти проверки не заменяют проверку поведения.
- Для запуска: проверь CLI `--help`, создание OpenAPI-схемы и `/health`
  без запросов к Steam или LLM.
- Для изменений логики: добавляй целевые тесты на значимое поведение и ошибки;
  внешние HTTP-запросы подменяй, файловые операции выполняй во временной директории.

В завершение кратко сообщи, какие файлы изменены, какие проверки выполнены
и что не удалось проверить с указанием причины.

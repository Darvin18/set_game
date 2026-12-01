# ТЗ для бэкенда — игра «Set» (FastAPI)

Общий контекст: веб-версия настольной игры Set. Фронтенд (HTML/CSS/JS, папка `frontend/`)
уже написан и ждёт API. Бэкенд на **Python + FastAPI**, раздаёт и API, и статику фронта —
поэтому фронт и бэк живут на одном origin (`http://localhost:8000`), CORS не нужен.

**Контракт API — смотри `docs/api.md`, он обязателен.** Формат карты:
`{"color": 0|1|2, "shape": 0|1|2, "count": 0|1|2, "fill": 0|1|2}`.
Ключевая математика игры: три карты — сет, когда **по каждому из 4 признаков
сумма значений % 3 == 0** (все одинаковые или все разные).

Запуск: `uvicorn backend.main:app --reload --port 8000` из корня репозитория.

Git-процесс: каждый работает в своей `feature/...` ветке от `develop`,
коммитит по кусочкам, пушит, открывает PR в `develop`. Мерджит через GitHub.

---

## УЧАСТНИК 2 — игровое ядро (ветка `feature/game-core`)

Чистая логика в `backend/game/`. **Никакого FastAPI здесь нет** — только Python,
чтобы всё покрывалось `unittest` без сервера.

### `backend/game/card.py`
- `Card` — `@dataclass(frozen=True)` с полями `color: int`, `shape: int`,
  `count: int`, `fill: int` (все 0..2).
- Метод `to_dict()` → `{"color": ..., "shape": ..., "count": ..., "fill": ...}`.

### `backend/game/deck.py`
- `Deck` — при создании генерирует все 81 карт: `itertools.product(range(3), repeat=4)`,
  тасует (`random.shuffle`).
- `draw(n)` → список до `n` карт (меньше, если колода кончается).
- Свойство `cards_left` → сколько осталось.

### `backend/game/rules.py`
- `is_set(cards) -> bool` — ровно 3 карты; по каждому признаку сумма % 3 == 0.
- `find_sets(board) -> list[tuple[int,int,int]]` — все тройки-индексы
  (`itertools.combinations`), образующие сет.

### `backend/game/session.py`
- `GameSession` — состояние одной партии: `deck`, `board: list[Card]` (12 на старте),
  `score`, `found_sets`.
- `check_set(i, j, k)` → `True/False`; при True: +3 к score, +1 к found_sets,
  карты убираются, из колоды докладывается до 12 (если колода не пуста).
- `add_three()` → добавляет до 3 карт на поле. До добора выбрасывает `ValueError`,
  если колода пуста или после добора на поле было бы больше 21 карты.
  При 21 карте фронтенд скрывает кнопку «Ещё 3 карты» по правилам в `docs/api.md`.
- `hint()` → кортеж индексов одного сета или `None`.
- `board_json()` → `[card.to_dict() for card in board]`.
- Свойство `game_over` — колода пуста И `find_sets(board)` пуст.

### Тесты участника 2 (практика 3, ветка `feature/tests-core`)
`tests/test_rules.py`, `tests/test_deck.py` — **модуль `unittest`**:
- `is_set`: минимум 2 валидных и 3 невалидных набора (в т.ч. «2 признака совпадают,
  1 — два одинаковых и одно другое» = НЕ сет).
- `Deck`: 81 карта, все уникальные; после `draw(12)` остаётся 69; `draw` на пустой
  колоде возвращает [].
- `find_sets`: на контрольном поле находит правильное число троек.
- `GameSession`: `check_set` верного сета убирает карты и докладывает до 12.

Запуск: `python -m unittest discover tests -v`.

---

## УЧАСТНИК 3 — API и инфраструктура

### Шаг 1 — ветка `feature/api-skeleton`
- `backend/requirements.txt`: `fastapi`, `uvicorn[standard]` (актуальные версии).
- `backend/main.py`:
  - `app = FastAPI()`
  - подключение роутеров `api/routes_game.py` и `api/routes_score.py`
    (`app.include_router(router, prefix="/api")`)
  - раздача статики: `app.mount("/", StaticFiles(directory="frontend", html=True))`
    — после mount'ов API-роутов, чтобы `/api/*` не перехватывался статикой.
- Пустые роутеры-заглушки в `backend/api/routes_game.py` и `routes_score.py`
  (`APIRouter()` + пару эндпоинтов, возвращающих `{"status": "ok"}`).

> Внимание: `main.py` правят оба — участник 2 тоже может добавлять туда include.
> Кто мёрджит вторым — разрешает конфликт (это нормально, так и задумано).

### Шаг 2 — ветка `feature/api-endpoints` (после мёрджа `game-core`)
Реальные эндпоинты по `docs/api.md`:

- `POST /api/game/new` → `{game_id, board, deck_left, score}`.
  `game_id` = `uuid4().hex[:8]`; сессии — in-memory `dict` в модуле routes_game.
- `GET /api/game/{id}` → `{board, deck_left, score, sets_on_board, game_over}`;
  `404` если нет такой игры.
- `POST /api/game/{id}/check` body `{"indices": [i,j,k]}` →
  `{valid: true, score, board, deck_left, game_over}` или `{valid: false, score}`.
- `POST /api/game/{id}/hint` → `{indices: [i,j,k]}` или `{indices: null}`.
- `POST /api/game/{id}/add3` → `{board, deck_left}`. Возвращает `400` при пустой
  колоде или если после добора на поле было бы больше 21 карты.
- `GET /api/leaderboard` → `{entries: [{name, score, time}]}` — топ-10 по score.
- `POST /api/leaderboard` body `{name, score, time}` → `201 {"ok": true}`.
- Leaderboard: **SQLite** (`sqlite3` из stdlib), файл `leaderboard.db`,
  таблица `entries(name TEXT, score INT, time INT)`. Файл добавить в `.gitignore`.

### Тесты участника 3 (практика 3, ветка `feature/tests-api`)
`tests/test_api.py` — `unittest` + `fastapi.testclient.TestClient`:
- `POST /api/game/new` → 200, в board 12 карт, deck_left=69.
- `check` с тремя индексами → 200, поле `valid` есть в ответе.
- `GET /api/game/несуществующий` → 404.
- `POST /api/leaderboard` + `GET` → запись появилась в топе.

### Установщик (практика 4, ветка `feature/installer`)
`installer/setup.iss` — скрипт **Inno Setup**: собирает `setup.exe`, который
распаковывает приложение в `%ProgramFiles%/set_game` (backend + frontend +
requirements.txt) и кладёт ярлык на `run.bat` — запуск
`python -m uvicorn backend.main:app --port 8000` + открытие браузера.
Сборка: `iscc installer/setup.iss`.

---

## Общий порядок мёрджей (обоим)

1. `feature/game-core` → develop (первым!)
2. `feature/api-skeleton` → develop
3. `feature/api-endpoints` → develop (тут вероятен конфликт в `main.py` — резолвить вдвоём, это нормально)
4. `feature/tests-*` → develop
5. `feature/installer` → develop

Критерий готовности: `uvicorn` поднялся, `http://localhost:8000` отдаёт игру,
в `docs/api.md` все эндпоинты живые, `python -m unittest discover tests -v` — зелёный.

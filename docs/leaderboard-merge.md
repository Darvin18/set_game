# Слияние develop с feature/leaderboard

При слиянии `origin/develop` в `feature/leaderboard` обе ветки изменили
инициализацию FastAPI в `backend/main.py`. В `develop` добавили название
приложения, а в `feature/leaderboard` подключили инициализацию SQLite.

Фактический вывод Git перед разрешением:

```text
git merge origin/develop
Auto-merging backend/main.py
CONFLICT (content): Merge conflict in backend/main.py
Automatic merge failed; fix conflicts and then commit the result.

git status --short
UU backend/main.py
```

Конфликтующие строки:

> ```text
> <<<<<<< HEAD
> app = FastAPI(lifespan=lifespan)
> app.state.leaderboard_path = Path(__file__).resolve().parent.parent / "leaderboard.db"
> =======
> app = FastAPI(title="SET Game")
> >>>>>>> origin/develop
> ```

В итоговом коде сохранили оба параметра и путь к базе:

```python
app = FastAPI(title="SET Game", lifespan=lifespan)
app.state.leaderboard_path = Path(__file__).resolve().parent.parent / "leaderboard.db"
```

Разрешение вошло в [merge-коммит e03b579](https://github.com/Darvin18/set_game/commit/e03b579b5c06849d80ae6c3b35a801e0d8fa6c72)
в рамках [PR №13](https://github.com/Darvin18/set_game/pull/13).
Команда `git show --remerge-diff e03b579` показывает конфликт и итоговое изменение.

После слияния проверили название в Swagger UI и OpenAPI, создание базы при запуске
и запись с чтением рекорда. Все 11 тестов прошли.

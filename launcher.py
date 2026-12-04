import argparse
import os
import threading
import time
import webbrowser
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

import uvicorn

from backend.main import app


HOST = "127.0.0.1"
PORT = 8000
GAME_URL = f"http://{HOST}:{PORT}/"


def open_browser_when_ready(server: uvicorn.Server) -> None:
    opener = build_opener(ProxyHandler({}))
    deadline = time.monotonic() + 10

    while time.monotonic() < deadline and not server.should_exit:
        if server.started:
            try:
                with opener.open(f"{GAME_URL}api/health", timeout=1) as response:
                    ready = response.status == 200
            except OSError:
                ready = False

            if ready and not server.should_exit:
                if not webbrowser.open(GAME_URL):
                    print(f"Откройте {GAME_URL} в браузере.")
                return

        time.sleep(0.1)

    if not server.should_exit:
        print(f"Игра не ответила за 10 секунд. Проверьте запуск сервера и откройте {GAME_URL}.")


def main():
    parser = argparse.ArgumentParser(description="Запуск SET Game")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Запустить сервер без открытия браузера.",
    )
    args = parser.parse_args()

    if os.name == "nt":
        local_app_data = os.environ.get("LOCALAPPDATA")
        data_root = Path(local_app_data) if local_app_data else Path.home() / "AppData" / "Local"
        game_data = data_root / "SET Game"
        game_data.mkdir(parents=True, exist_ok=True)
        app.state.leaderboard_path = game_data / "leaderboard.db"

    config = uvicorn.Config(app, host=HOST, port=PORT)
    server = uvicorn.Server(config)
    if not args.no_browser:
        threading.Thread(target=open_browser_when_ready, args=(server,), daemon=True).start()
    server.run()


if __name__ == "__main__":
    main()

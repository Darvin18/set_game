"""Локальный запуск сайта SET со встречами и профилями."""

import argparse
import os
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.client import HTTPConnection, HTTPException
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8015
MEETINGS = "/projects/list/"
URL = f"http://{HOST}:{PORT}{MEETINGS}"


def use_web_environment():
    env = ROOT / ".venv-web"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if python.is_file() and Path(sys.prefix) != env:
        os.execv(str(python), [str(python), str(ROOT / "launcher.py"), *sys.argv[1:]])


def start_local_database(host):
    # Управляем только отдельной базой из папки этого проекта.
    data = ROOT / ".pgdata"
    if host != str(data) or not data.is_dir():
        return

    version = (data / "PG_VERSION").read_text().strip()
    pg_ctl = Path("/usr/lib/postgresql") / version / "bin/pg_ctl"
    if not pg_ctl.is_file():
        pg_ctl = shutil.which("pg_ctl")
    if not pg_ctl:
        # PyCharm в Flatpak видит сокет базы, но не видит системный pg_ctl.
        from django.db import OperationalError, connection

        try:
            connection.ensure_connection()
        except OperationalError:
            sys.exit(
                f"Локальная PostgreSQL {version} недоступна. "
                "Запустите базу и повторите запуск SET."
            )
        connection.close()
        return

    command = [pg_ctl, "-D", data]
    status = subprocess.run([*command, "status"], stdout=subprocess.DEVNULL)
    if status.returncode == 3:
        print("Запускаю PostgreSQL…", flush=True)
        subprocess.run([*command, "-l", data / "server.log", "start"], check=True)
    elif status.returncode != 0:
        sys.exit("Не удалось проверить PostgreSQL. Проверьте каталог .pgdata.")


def site_ready():
    connection = HTTPConnection(HOST, PORT, timeout=2)
    try:
        connection.request("GET", MEETINGS)
        response = connection.getresponse()
        return response.status == 200 and b"/static/club.css" in response.read()
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def open_when_ready():
    for _ in range(100):
        if site_ready():
            webbrowser.open(URL)
            return
        time.sleep(0.1)
    print(f"Проверьте запуск сервера и откройте {URL}")


def main():
    parser = argparse.ArgumentParser(description="Запуск сайта SET")
    parser.add_argument("--no-browser", action="store_true", help="Запустить без браузера")
    args = parser.parse_args()

    use_web_environment()
    try:
        from django.core.management import execute_from_command_line
        from dotenv import load_dotenv
    except ImportError:
        sys.exit("Установите зависимости веб-версии по инструкции в README.md.")

    load_dotenv(ROOT / ".env")
    if not os.getenv("SECRET_KEY"):
        sys.exit("Заполните .env по примеру .env.example. Инструкция в README.md.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    start_local_database(os.getenv("DB_HOST"))
    print(f"Встречи SET — {URL}", flush=True)
    if site_ready():
        if not args.no_browser:
            webbrowser.open(URL)
        return

    if not args.no_browser:
        threading.Thread(target=open_when_ready, daemon=True).start()
    execute_from_command_line(["manage.py", "runserver", f"{HOST}:{PORT}", "--noreload"])


if __name__ == "__main__":
    main()

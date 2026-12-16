import json
from uuid import UUID, uuid4

from django.db import transaction
from django.db.models import F
from django.db.models.functions import Extract, Floor
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from backend.game.rules import find_sets
from backend.game.session import GameSession
from projects.models import Project
from .models import Game


@ensure_csrf_cookie
def board(request):
    return render(request, "index.html")


def health(request):
    return JsonResponse({"status": "ok"})


def read_data(request):
    if request.content_type in ("multipart/form-data", "application/x-www-form-urlencoded"):
        return request.POST.dict()
    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        return None
    if isinstance(data, dict):
        return data
    return None


def find_game(request, game_id, lock=False):
    try:
        game_id = UUID(str(game_id))
    except ValueError:
        return None
    games = Game.objects.filter(pk=game_id)
    if lock:
        games = games.select_for_update()
    if request.user.is_authenticated:
        return games.filter(player=request.user).first()
    key = request.session.get("guest_key")
    if key:
        return games.filter(guest_key=key, player=None).first()
    return None


def not_found():
    return JsonResponse({"detail": "Партия недоступна"}, status=404)


def game_data(game):
    data = {
        "game_id": str(game.id),
        "board": game.board,
        "deck_left": len(game.deck),
        "score": game.score,
        "sets_on_board": len(find_sets(game.restore().board)),
        "found_sets": game.found_sets,
        "elapsed_seconds": game.seconds(),
        "game_over": game.finished_at is not None,
        "published": game.published_at is not None,
        "guest": bool(game.guest_key),
    }
    if game.project_id is not None and game.player_id is not None:
        data["training"] = game.project.training_progress(game.player_id)
    return data


@require_POST
@transaction.atomic
def new_game(request):
    data = read_data(request)
    if data is None:
        return JsonResponse({"detail": "Некорректный запрос"}, status=400)
    game = Game()
    if "project_id" in data:
        if not request.user.is_authenticated:
            return JsonResponse({"detail": "Войдите в аккаунт"}, status=401)
        pk = data["project_id"]
        if type(pk) is not int or not 0 < pk < 2**63:
            return JsonResponse({"detail": "Неверный номер встречи"}, status=400)
        project = Project.objects.select_for_update().filter(pk=pk).first()
        if not project:
            return JsonResponse({"detail": "Встреча не найдена"}, status=404)
        if not project.participants.filter(pk=request.user.pk).exists():
            return JsonResponse({"detail": "Сначала запишитесь на встречу"}, status=403)
        if project.status == "closed":
            return JsonResponse({"detail": "Встреча закрыта для новых партий"}, status=409)
        game.project = project
    if request.user.is_authenticated:
        game.player = request.user
    else:
        if "guest_key" not in request.session:
            request.session["guest_key"] = uuid4().hex
        game.guest_key = request.session["guest_key"]
    game.save_state(GameSession())
    return JsonResponse(game_data(game))


@require_GET
def state(request, game_id):
    game = find_game(request, game_id)
    if not game:
        return not_found()
    return JsonResponse(game_data(game))


@require_POST
def hint(request, game_id):
    game = find_game(request, game_id)
    if not game:
        return not_found()
    return JsonResponse({"indices": game.restore().hint()})


@require_POST
@transaction.atomic
def move(request, game_id, action):
    game = find_game(request, game_id, lock=True)
    if not game:
        return not_found()
    if game.finished_at:
        return JsonResponse({"detail": "Партия окончена"}, status=409)
    session = game.restore()
    if action == "check":
        data = read_data(request)
        indices = data.get("indices") if data else None
        if not isinstance(indices, list) or len(indices) != 3 or not all(type(i) is int for i in indices):
            return JsonResponse({"detail": "Выберите три карты"}, status=400)
        if not session.check_set(*indices):
            return JsonResponse({"valid": False, "score": game.score})
    else:
        try:
            session.add_three()
        except ValueError:
            return JsonResponse({"detail": "Нельзя добавить карты"}, status=400)
    game.save_state(session)
    result = game_data(game)
    if action == "check":
        result["valid"] = True
    return JsonResponse(result)


@require_http_methods(["GET", "POST"])
def leaderboard(request):
    if request.method == "POST":
        return publish(request)
    games = Game.objects.filter(published_at__isnull=False).select_related("player")
    seconds = Floor(Extract(F("finished_at") - F("started_at"), "epoch"))
    games = games.order_by("-score", seconds, "published_at")
    entries = []
    for game in games[:10]:
        name = game.player.name if game.player else game.guest_name or "Игрок"
        entries.append({"name": name, "score": game.score, "time": game.seconds()})
    return JsonResponse({"entries": entries})


@transaction.atomic
def publish(request):
    data = read_data(request)
    if not data or "game_id" not in data:
        return JsonResponse({"detail": "Укажите номер партии"}, status=400)
    game = find_game(request, data["game_id"], lock=True)
    if not game:
        return not_found()
    if not game.finished_at:
        return JsonResponse({"detail": "Партия ещё идёт"}, status=409)
    if game.published_at:
        return JsonResponse({"ok": True})
    if game.guest_key:
        name = data.get("name")
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 124:
            return JsonResponse({"detail": "Введите имя длиной до 124 символов"}, status=400)
        game.guest_name = name.strip()
    game.published_at = timezone.now()
    game.save(update_fields=["published_at", "guest_name"])
    return JsonResponse({"ok": True}, status=201)

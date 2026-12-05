param(
    [Parameter(Mandatory = $true)] # нужно чтоб обязательный параметр был
    [string]$InstallerPath,

    [Parameter(Mandatory = $true)]
    [string]$LogDir
)

$ErrorActionPreference = "Stop" # чтоб скриптик падал

$InstallerPath = (Resolve-Path $InstallerPath).Path # превращает в абсолютный путь
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$LogDir = (Resolve-Path $LogDir).Path

# в temp кидаем для проверки. Чтобы если у нас была уже игра установлена она на свежей
# сборке тестила
$installDir = Join-Path $env:TEMP ("set-game-install-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $installDir | Out-Null

$installLog = Join-Path $LogDir "setup.log"
$serverOutLog = Join-Path $LogDir "server-out.log"
$serverErrLog = Join-Path $LogDir "server-err.log"

$server = $null
try {
    Write-Host "== Тихая установка: $InstallerPath -> $installDir"
    $arguments = @(
        "/SP-",
        "/VERYSILENT",
        "/SUPPRESSMSGBOXES",
        "/NORESTART",
        "/LOG=`"$installLog`"",
        "/DIR=`"$installDir`""
    )
    $installer = Start-Process -FilePath $InstallerPath -ArgumentList $arguments -Wait -PassThru
    if ($installer.ExitCode -ne 0) {
        throw "Установщик завершился с кодом $($installer.ExitCode). Журнал: $installLog"
    }

    $exePath = Join-Path $installDir "SETGame.exe"
    if (-not (Test-Path $exePath)) {
        throw "SETGame.exe не найден в папке установки $installDir. Журнал: $installLog"
    }
    Write-Host "== Установлено: $exePath"

    $portBusy = $false
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 8000)
        $listener.Start()
        $listener.Stop()
    } catch {
        $portBusy = $true
    }
    if ($portBusy) {
        throw "Порт 8000 уже занят — сервер игры не сможет запуститься. Освободите порт и повторите."
    }

    Write-Host "== Запуск сервера: $exePath --no-browser"
    $server = Start-Process -FilePath $exePath -ArgumentList "--no-browser" `
        -RedirectStandardOutput $serverOutLog -RedirectStandardError $serverErrLog -PassThru

    $deadline = (Get-Date).AddSeconds(30)
    $healthy = $false
    while ((Get-Date) -lt $deadline) {
        if ($server.HasExited) {
            throw "SETGame.exe завершился с кодом $($server.ExitCode). Журналы: $serverOutLog, $serverErrLog"
        }
        try {
            $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/health" -TimeoutSec 2
            if ($health.status -eq "ok") {
                $healthy = $true
                break
            }
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if (-not $healthy) {
        throw "Сервер не ответил на /api/health за 30 секунд. Журналы: $serverOutLog, $serverErrLog"
    }
    Write-Host "== /api/health: $($health.status)"

    $page = Invoke-WebRequest -Uri "http://127.0.0.1:8000/" -TimeoutSec 5 -UseBasicParsing
    if ($page.StatusCode -ne 200 -or $page.Content -notmatch 'id="board"') {
        throw "GET / вернул код $($page.StatusCode) без разметки игрового поля"
    }
    Write-Host "== GET /: страница игры отдана ($($page.StatusCode))"

    $static = Invoke-WebRequest -Uri "http://127.0.0.1:8000/css/style.css" -TimeoutSec 5 -UseBasicParsing
    if ($static.StatusCode -ne 200 -or $static.Content.Length -eq 0) {
        throw "Статика /css/style.css недоступна: код $($static.StatusCode)"
    }
    Write-Host "== Статика: /css/style.css отдан ($($static.StatusCode))"

    $game = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/game/new" -Method Post -TimeoutSec 5
    if ($game.board.Count -ne 12 -or $game.deck_left -ne 69 -or $game.score -ne 0) {
        throw "Неожиданный ответ POST /api/game/new: board=$($game.board.Count), deck_left=$($game.deck_left), score=$($game.score)"
    }
    Write-Host "== POST /api/game/new: board=12, deck_left=69, score=0"

    Write-Host "== Проверка установленной игры прошла успешно"
} finally {
    if ($server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
        Write-Host "== Процесс сервера (PID $($server.Id)) остановлен"
    }
}

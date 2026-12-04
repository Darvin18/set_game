$ErrorActionPreference = 'Stop'

$buildScript = Join-Path $PSScriptRoot 'scripts/build-windows.ps1'
$installTestScript = Join-Path $PSScriptRoot 'scripts/test-installed.ps1'
$installerPath = Join-Path $PSScriptRoot 'installer/output/SET-Game-Setup-x64.exe'
$logDir = Join-Path $PSScriptRoot 'build/ci-logs'

foreach ($scriptPath in @($buildScript, $installTestScript)) {
    if (-not (Test-Path -LiteralPath $scriptPath -PathType Leaf)) {
        throw "Не найден скрипт $scriptPath. Обновите рабочую копию проекта."
    }
}

New-Item -ItemType Directory -Path $logDir -Force | Out-Null

Push-Location -LiteralPath $PSScriptRoot
try {
    Write-Host 'Сборка Windows-установщика'
    & pwsh -NoProfile -NonInteractive -File $buildScript -LogDir $logDir
    if ($LASTEXITCODE -ne 0) {
        throw "Сборка завершилась с кодом $LASTEXITCODE. Журналы в $logDir."
    }

    if (-not (Test-Path -LiteralPath $installerPath -PathType Leaf)) {
        throw "После сборки не найден установщик $installerPath."
    }

    Write-Host 'Проверка установленной игры'
    & pwsh -NoProfile -NonInteractive -File $installTestScript -InstallerPath $installerPath -LogDir $logDir
    if ($LASTEXITCODE -ne 0) {
        throw "Проверка установки завершилась с кодом $LASTEXITCODE. Журналы в $logDir."
    }

    Write-Host "Готов установщик $installerPath"
    Write-Host "Журналы сохранены в $logDir"
}
finally {
    Pop-Location
}

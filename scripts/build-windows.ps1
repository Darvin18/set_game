param(
    [Parameter(Mandatory = $true)]
    [string]$LogDir
)

$ErrorActionPreference = 'Stop'

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$LogDir = (Resolve-Path -LiteralPath $LogDir).Path
$projectRoot = Split-Path -Parent $PSScriptRoot

function Invoke-LoggedCommand {
    param(
        [string]$Executable,
        [string[]]$CommandArguments,
        [string]$LogPath
    )

    Write-Host "== $Executable $($CommandArguments -join ' ')"
    # Windows PowerShell exposes native stderr as error records.
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    & $Executable @CommandArguments 2>&1 |
        ForEach-Object {
            if ($_ -is [System.Management.Automation.ErrorRecord]) {
                $_.Exception.Message
            } else {
                $_.ToString()
            }
        } |
        Tee-Object -FilePath $LogPath -ErrorAction Stop
    $exitCode = $LASTEXITCODE

    if ($exitCode -ne 0) {
        throw "$Executable exited with code $exitCode. See $LogPath."
    }
}

Push-Location -LiteralPath $projectRoot
try {
    $python = (Get-Command python -CommandType Application | Select-Object -First 1).Source
    $compiler = (Get-Command ISCC.exe -CommandType Application | Select-Object -First 1).Source

    $toolsLog = Join-Path $LogDir 'tools.log'
    Invoke-LoggedCommand $python @('--version') $toolsLog
    "Inno Setup compiler: $compiler" |
        Tee-Object -FilePath $toolsLog -Append

    Invoke-LoggedCommand $python @('-m', 'pip', 'install', '-r', 'tests/requirements.txt', 'pyinstaller') (Join-Path $LogDir 'pip.log')
    Invoke-LoggedCommand $python @('-m', 'pip', '--version') (Join-Path $LogDir 'pip-version.log')
    Invoke-LoggedCommand $python @('-m', 'PyInstaller', '--version') (Join-Path $LogDir 'pyinstaller-version.log')
    Invoke-LoggedCommand $python @('-m', 'unittest', 'discover', 'tests', '-v') (Join-Path $LogDir 'unittest.log')

    Invoke-LoggedCommand $python @('-m', 'PyInstaller', '--clean', '--noconfirm', '--distpath', 'dist', 'installer/set-game.spec') (Join-Path $LogDir 'pyinstaller.log')
    $bundleFiles = @('dist/SETGame/SETGame.exe', 'dist/SETGame/_internal/frontend/index.html')
    foreach ($path in $bundleFiles) {
        $file = Get-Item -LiteralPath $path
        if ($file.PSIsContainer -or $file.Length -le 0) {
            throw "Missing or empty bundle file: $path"
        }
    }

    $startedAt = [DateTime]::UtcNow
    Invoke-LoggedCommand $compiler @('installer\setup.iss') (Join-Path $LogDir 'iscc.log')
    $installer = Get-Item -LiteralPath 'installer/output/SET-Game-Setup-x64.exe'
    if ($installer.PSIsContainer -or $installer.Length -le 0 -or $installer.LastWriteTimeUtc -lt $startedAt) {
        throw "Inno Setup did not create a new non-empty installer: $($installer.FullName)"
    }

    Write-Host "Installer: $($installer.FullName) ($($installer.Length) bytes)"
} finally {
    Pop-Location
}

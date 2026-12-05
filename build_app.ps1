param([string] $OutputDirectory = 'dist/variant15')
$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Создайте окружение .venv и установите зависимости из requirements.txt.'
}
Push-Location $PSScriptRoot
try {
    & $python -m PyInstaller --noconfirm --windowed --onedir --name FishingWorld --distpath $OutputDirectory `
        --add-data 'assets:assets' --icon 'assets/Мир рыбалки.ico' launch_fishing.py
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller не собрал приложение.' }
}
finally {
    Pop-Location
}

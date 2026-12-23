# Optional: automatic Moodle pull every 4 hours while this PC is on.
# /setup runs this for you; by hand:
#   powershell -ExecutionPolicy Bypass -File "<Studienordner>\_assistant\tools\auto_fetch.ps1"
# Re-running is safe (updates the task, skips what's already done).

$ErrorActionPreference = 'Stop'
$tools  = $PSScriptRoot
$fetch  = Join-Path $tools 'moodle_fetch.py'
$task   = 'Study Assistant Moodle-Abruf'

Write-Host "`n== Study Assistant: automatischer Moodle-Abruf ==`n"

# 1. Python
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py -or $py.Source -like '*WindowsApps*') {
    Write-Host "Python fehlt. Installieren (z.B. 'winget install Python.Python.3.13' oder python.org, Haken bei 'Add to PATH'),"
    Write-Host "dann PowerShell neu öffnen und dieses Skript erneut starten."
    exit 1
}
$pyw = Join-Path (Split-Path $py.Source) 'pythonw.exe'
if (-not (Test-Path $pyw)) { $pyw = $py.Source }
Write-Host "[1/4] Python: $($py.Source)"

# 2. Libraries for the text index
Write-Host "[2/4] Bibliotheken installieren (pymupdf, python-pptx, python-docx, certifi, pypdf) ..."
& $py.Source -m pip install --user --quiet --disable-pip-version-check --prefer-binary pymupdf python-pptx python-docx certifi pypdf
if ($LASTEXITCODE -ne 0) { throw "pip install fehlgeschlagen" }
# Self-test: python-docx/-pptx need lxml; a mismatched lxml build fails with "DLL load failed while importing etree"
function Test-Libs {
    $old = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    & $py.Source -c "import lxml.etree, pymupdf, pptx, docx, certifi" 2>&1 | Out-Null
    $ok = ($LASTEXITCODE -eq 0); $ErrorActionPreference = $old; return $ok
}
if (-not (Test-Libs)) {
    Write-Host "      lxml defekt – wird neu installiert ..."
    & $py.Source -m pip install --user --quiet --disable-pip-version-check --force-reinstall --no-cache-dir lxml
    if (-not (Test-Libs)) {
        Write-Host "      Hinweis: lxml bleibt defekt – Word/PowerPoint werden über den eingebauten Fallback gelesen (gleicher Text)."
    } else { Write-Host "      lxml repariert." }
}

# 3. Moodle access on this PC (own token, stored in %APPDATA%, not in the study folder)
$token = Join-Path $env:APPDATA 'StudyAssistant\moodle_token.txt'
if (Test-Path $token) {
    Write-Host "[3/4] Moodle-Zugang ist auf diesem PC schon eingerichtet."
} else {
    Write-Host "[3/4] Moodle-Anmeldung (Browser öffnet sich, danach 'Link öffnen' bestätigen) ..."
    & $py.Source $fetch --setup
    if (-not (Test-Path $token)) { throw "Moodle-Anmeldung nicht abgeschlossen" }
}

# 4. Scheduled task: every 4 hours while logged on, catches up after sleep, no console window
Write-Host "[4/4] Geplante Aufgabe '$task' anlegen (alle 4 Stunden) ..."
$action   = New-ScheduledTaskAction -Execute $pyw -Argument "`"$fetch`""
$trigger  = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Hours 4)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $settings -Force `
    -Description 'Lädt neue Moodle-Unterlagen in den Studienordner und aktualisiert den Index.' | Out-Null

Write-Host "`nFertig. Erster Lauf in ca. 1 Minute, danach alle 4 Stunden, solange der PC an ist."
Write-Host "Log:        $env:LOCALAPPDATA\StudyAssistant\moodle_fetch.log"
Write-Host "Ergebnis:   _assistant\moodle\last-run.md"
Write-Host "Entfernen:  Unregister-ScheduledTask -TaskName '$task'"

# Itinerari di viaggio - installazione sul PC
param([string]$Dest = (Join-Path $env:LOCALAPPDATA 'ItinerariDiViaggio'), [switch]$NoShortcuts)
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot 'app'
if (-not (Test-Path (Join-Path $src 'index.html'))) { Write-Host 'Cartella "app" non trovata accanto a questo file.' -ForegroundColor Red; exit 1 }

# Browser: Microsoft Edge (gia presente in Windows), altrimenti Google Chrome
$browser = $null
foreach ($k in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe','HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe')) {
  try { $p = (Get-ItemProperty -Path $k -ErrorAction Stop).'(default)'; if ($p -and (Test-Path $p)) { $browser = $p; break } } catch {}
}
if (-not $browser) {
  foreach ($p in @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Google\Chrome\Application\chrome.exe")) { if (Test-Path $p) { $browser = $p; break } }
}
if (-not $browser) { Write-Host 'Non trovo Microsoft Edge ne Google Chrome. Installane uno e riprova.' -ForegroundColor Red; exit 1 }

# Copia l'app (i viaggi salvati stanno in "dati" e non vengono toccati dagli aggiornamenti)
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
$appDir = Join-Path $Dest 'app'
if (Test-Path $appDir) { Remove-Item -Recurse -Force $appDir }
Copy-Item -Recurse -Force $src $appDir
# Windows riconosce l'app dalla fine dell'indirizzo: con un nome tutto suo non si confonde con altre app
# (i viaggi salvati restano: sono legati alla cartella "dati", non al nome della pagina)
Rename-Item (Join-Path $appDir 'index.html') 'itinerari.html'
New-Item -ItemType Directory -Force -Path (Join-Path $Dest 'dati') | Out-Null
Copy-Item -Force (Join-Path $PSScriptRoot 'disinstalla.ps1') (Join-Path $Dest 'disinstalla.ps1')

$url = 'file:///' + ((Join-Path $appDir 'itinerari.html') -replace '\\','/' -replace ' ','%20')
$launchArgs = "--app=`"$url`" --user-data-dir=`"$(Join-Path $Dest 'dati')`" --no-first-run --disable-sync --disable-features=Translate --window-size=1200,860"
Set-Content -Path (Join-Path $Dest 'avvio.txt') -Value "$browser`r`n$launchArgs" -Encoding UTF8

if (-not $NoShortcuts) {
  $sh = New-Object -ComObject WScript.Shell
  foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) {
    # da zero: Edge scrive nei collegamenti vecchi un segno che confonde l'icona nella barra
    $f = Join-Path $dir 'Itinerari di viaggio.lnk'
    if (Test-Path $f) { Remove-Item -Force $f }
    $lnk = $sh.CreateShortcut($f)
    $lnk.TargetPath = $browser
    $lnk.Arguments = $launchArgs
    $lnk.IconLocation = (Join-Path $appDir 'icon.ico') + ',0'
    $lnk.Description = 'Itinerari di viaggio - crea l''itinerario giorno per giorno'
    $lnk.WorkingDirectory = $Dest
    $lnk.Save()
  }
  $un = $sh.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Programs')) 'Disinstalla Itinerari di viaggio.lnk'))
  $un.TargetPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
  $un.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$(Join-Path $Dest 'disinstalla.ps1')`" -Wait"
  $un.IconLocation = (Join-Path $appDir 'icon.ico') + ',0'
  $un.Save()
}
Write-Host ''
Write-Host '  Itinerari di viaggio installato!' -ForegroundColor Green
Write-Host '  Trovi l''icona sul Desktop e nel menu Start.'
Write-Host ''

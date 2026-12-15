# Itinerari di viaggio - disinstallazione dal PC
param([switch]$Wait)
$ErrorActionPreference = 'SilentlyContinue'
$dest = Join-Path $env:LOCALAPPDATA 'ItinerariDiViaggio'
$ok = Read-Host 'Disinstallare Itinerari di viaggio da questo computer? (s/N)'
if ($ok -notmatch '^[sS]') { Write-Host 'Va bene, non ho toccato niente.'; if ($Wait) { Read-Host 'Premi Invio per chiudere' | Out-Null }; exit }
foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) { Remove-Item -Force (Join-Path $dir 'Itinerari di viaggio.lnk') }
Remove-Item -Force (Join-Path ([Environment]::GetFolderPath('Programs')) 'Disinstalla Itinerari di viaggio.lnk')
# chiude la finestra dell'app se e' aperta (usa la cartella "dati" come profilo del browser)
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$dest\dati*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Milliseconds 800
Remove-Item -Recurse -Force (Join-Path $dest 'app')
$r = Read-Host 'Vuoi cancellare anche i viaggi salvati? Non si potranno recuperare. (s/N)'
if ($r -match '^[sS]') { Remove-Item -Recurse -Force $dest; Write-Host 'Viaggi cancellati.' }
else { Write-Host "I viaggi restano in $dest\dati: reinstallando l'app li ritroverai." }
Write-Host 'Itinerari di viaggio disinstallato.' -ForegroundColor Green
if ($Wait) { Read-Host 'Premi Invio per chiudere' | Out-Null }

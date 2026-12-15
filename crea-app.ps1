# Crea l'app Android: uscita\itinerari-di-viaggio.apk (da provare) e .aab (per il Play Store)
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
$env:JAVA_HOME = [Environment]::GetEnvironmentVariable("JAVA_HOME","User")
$env:ANDROID_HOME = [Environment]::GetEnvironmentVariable("ANDROID_HOME","User")
Set-Location $PSScriptRoot

npx cap sync android
Push-Location android
.\gradlew.bat assembleRelease bundleRelease --console=plain
if ($LASTEXITCODE -ne 0) { Pop-Location; throw "Compilazione non riuscita" }
Pop-Location

New-Item -ItemType Directory -Force uscita | Out-Null
Copy-Item android\app\build\outputs\apk\release\app-release.apk uscita\itinerari-di-viaggio.apk -Force
Copy-Item android\app\build\outputs\bundle\release\app-release.aab uscita\itinerari-di-viaggio.aab -Force
Write-Host "Fatto: cartella 'uscita'"

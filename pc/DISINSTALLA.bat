@echo off
title Disinstallazione Itinerari di viaggio
powershell -NoProfile -ExecutionPolicy Bypass -File "%LOCALAPPDATA%\ItinerariDiViaggio\disinstalla.ps1"
pause

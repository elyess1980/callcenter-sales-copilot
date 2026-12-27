@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Arret de CallCenter Sales Copilot...
docker compose down
echo.
echo Serveur arrete. Vos donnees restent dans le dossier du projet.
pause

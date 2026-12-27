@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================
echo  CallCenter Sales Copilot - demarrage
echo ============================================

where docker >nul 2>&1
if errorlevel 1 (
  echo ERREUR: Docker Desktop n'est pas installe ou n'est pas dans le PATH.
  echo Installez-le depuis https://www.docker.com/products/docker-desktop/
  pause
  exit /b 1
)

docker info >nul 2>&1
if not errorlevel 1 goto docker_ready

echo Docker Desktop n'est pas demarre. Ouverture...
set "DOCKER_EXE="
if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" set "DOCKER_EXE=%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
if not defined DOCKER_EXE if exist "%LOCALAPPDATA%\Programs\DockerDesktop\Docker Desktop.exe" set "DOCKER_EXE=%LOCALAPPDATA%\Programs\DockerDesktop\Docker Desktop.exe"
if not defined DOCKER_EXE if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" set "DOCKER_EXE=%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
if defined DOCKER_EXE (
  start "" "%DOCKER_EXE%"
) else (
  echo ERREUR: ouvrez Docker Desktop a la main, puis relancez ce fichier.
  pause
  exit /b 1
)

echo Attente de Docker ^(2 minutes maximum^)...
for /l %%i in (1,1,60) do (
  ping -n 3 127.0.0.1 >nul
  docker info >nul 2>&1 && goto docker_ready
)
echo ERREUR: Docker ne demarre pas. Redemarrez l'ordinateur, puis reessayez.
pause
exit /b 1

:docker_ready
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo ATTENTION: le fichier .env vient d'etre cree.
  echo Mettez votre cle GROQ_API_KEY dedans, enregistrez, puis relancez ce fichier.
  notepad ".env"
  pause
  exit /b 1
)

findstr /b /c:"GROQ_API_KEY=gsk_" ".env" >nul 2>&1
if errorlevel 1 (
  echo ATTENTION: la cle GROQ_API_KEY semble absente dans .env
  echo Le serveur demarre quand meme, mais les reponses echoueront.
)

echo Construction de l'image et demarrage du serveur...
docker compose up -d --build
if errorlevel 1 (
  echo ERREUR: le demarrage a echoue. Lisez les messages ci-dessus.
  pause
  exit /b 1
)

echo Attente du serveur ^(1 minute maximum^)...
for /l %%i in (1,1,30) do (
  ping -n 3 127.0.0.1 >nul
  curl -s -o nul http://127.0.0.1:8000/health && goto server_ready
)
echo ERREUR: le serveur ne repond pas. Verifiez avec: docker logs callcenter-sales-copilot
pause
exit /b 1

:server_ready
echo.
echo ============================================
echo  Serveur pret: http://127.0.0.1:8000/docs
echo  Conteneur : callcenter-sales-copilot
echo  Pour arreter: double-cliquez sur stop.bat
echo ============================================
start "" http://127.0.0.1:8000/docs
pause

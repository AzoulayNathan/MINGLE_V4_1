@echo off
cd /d "%~dp0"
echo Fermez le serveur MINGLE avant de continuer. Ce script renomme uniquement data\showcase.sqlite.
choice /M "Reinitialiser les donnees fictives"
if errorlevel 2 exit /b 0
if exist data\showcase.sqlite ren data\showcase.sqlite showcase-backup-%RANDOM%.sqlite
call START_MINGLE.bat

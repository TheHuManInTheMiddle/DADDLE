@echo off
chcp 65001 >nul
title D.A.D.D.L.E. Studio
cd /d "%~dp0"

if not exist "workspace" mkdir "workspace"
if not exist "output" mkdir "output"

echo Startar D.A.D.D.L.E. Studio...
python server.py
if errorlevel 1 (
    echo.
    echo [FEL] Kunde inte starta server.py. Kontrollera att Python, Pillow och NumPy är installerade.
    pause
)

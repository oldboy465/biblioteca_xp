@echo off
cd /d "%~dp0"
title Biblioteca XP - Inicializacao da Estrutura Modular

echo ============================================================================
echo   METODO CONSULTORIA - SUITE XP CLASSIC
echo   Criando estrutura modular de Biblioteca XP (v1.0.0.2026)...
echo ============================================================================

mkdir "src" 2>nul
mkdir "assets" 2>nul
mkdir "build_artifacts" 2>nul
mkdir "Data" 2>nul
mkdir "Config" 2>nul
mkdir "Logs" 2>nul
mkdir "Backups" 2>nul
mkdir "Exports" 2>nul
mkdir "Documentation" 2>nul

if not exist "main.py" copy /y NUL "main.py" >nul
if not exist "src\__init__.py" copy /y NUL "src\__init__.py" >nul
if not exist "src\config_metadados.py" copy /y NUL "src\config_metadados.py" >nul
if not exist "src\banco_dados.py" copy /y NUL "src\banco_dados.py" >nul
if not exist "src\classificador_autonomo.py" copy /y NUL "src\classificador_autonomo.py" >nul
if not exist "src\exportador_backup.py" copy /y NUL "src\exportador_backup.py" >nul
if not exist "src\interface_xp.py" copy /y NUL "src\interface_xp.py" >nul
if not exist "src\janelas_info.py" copy /y NUL "src\janelas_info.py" >nul
if not exist "gerar_artefatos_build.py" copy /y NUL "gerar_artefatos_build.py" >nul

echo.
echo [OK] Diretorios e arquivos base criados em: %CD%
echo.
pause
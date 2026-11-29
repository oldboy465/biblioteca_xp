@echo off
cd /d "%~dp0"
title Compilacao Oficial - Biblioteca XP v1.0.0.2026

echo ============================================================================
echo   COMPILANDO Biblioteca XP (biblioteca_xp.exe) - MODO PORTATIL OFFLINE
echo ============================================================================

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no PATH. Instale Python 3.12+ e tente novamente.
    pause
    exit /b 1
)

echo [1/5] Verificando e instalando dependencias no ambiente de desenvolvimento...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias.
    pause
    exit /b 1
)

echo [2/5] Limpando pastas temporarias anteriores...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "biblioteca_xp.spec" del /f /q "biblioteca_xp.spec"

echo [3/5] Compilando executavel com PyInstaller (--onefile --windowed)...
python -m PyInstaller --noconfirm --onefile --windowed --clean ^
    --name "biblioteca_xp" ^
    --version-file "version_info.txt" ^
    --manifest "app.manifest" ^
    --add-data "LICENSE.txt;." ^
    --add-data "README.txt;." ^
    main.py

if errorlevel 1 (
    echo [ERRO] Falha na compilacao do PyInstaller.
    pause
    exit /b 1
)

echo [4/5] Verificando executavel e gerando SHA256SUMS.txt...
if not exist "dist\biblioteca_xp.exe" (
    echo [ERRO] Executavel nao foi gerado em dist\.
    pause
    exit /b 1
)

copy /y "LICENSE.txt" "dist" >nul
copy /y "README.txt" "dist" >nul
copy /y "CHANGELOG.txt" "dist" >nul
copy /y "BUILD_INFO.txt" "dist" >nul

powershell -Command "Get-FileHash 'dist\biblioteca_xp.exe','dist\LICENSE.txt','dist\README.txt' -Algorithm SHA256 | ForEach-Object { $_.Hash + ' *' + (Split-Path $_.Path -Leaf) } | Out-File -Encoding utf8 'dist\SHA256SUMS.txt'"

echo [5/5] Compilacao concluida com sucesso!
echo Executavel pronto em: dist\biblioteca_xp.exe
echo Hashes registrados em: dist\SHA256SUMS.txt
echo.
pause

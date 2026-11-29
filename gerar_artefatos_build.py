# -*- coding: utf-8 -*-
"""
Gerador de Artefatos Oficiais de Distribuição, Metadados PE, Manifesto, SBOM e Build.
Biblioteca XP - Método Consultoria
"""

import json
from datetime import datetime
from pathlib import Path
from src import config_metadados as cfg

RAIZ = Path(__file__).resolve().parent


def gerar_todos_artefatos() -> None:
    (RAIZ / "Documentation").mkdir(parents=True, exist_ok=True)

    # 1. requirements.txt
    (RAIZ / "requirements.txt").write_text(
        "PyMuPDF==1.24.14\n"
        "openpyxl==3.1.5\n"
        "python-docx==1.1.2\n"
        "pyinstaller==6.11.1\n",
        encoding="utf-8",
    )

    # 2. version_info.txt (Português Brasileiro - 1046 / 041604B0)
    version_info = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={cfg.VERSION_TUPLE},
    prodvers={cfg.VERSION_TUPLE},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'041604B0',
        [StringStruct(u'CompanyName', u'{cfg.ORGANIZATION}'),
        StringStruct(u'FileDescription', u'{cfg.APP_NAME} - Sistema Offline de Catalogação Autônoma e Gestão de Acervo'),
        StringStruct(u'FileVersion', u'{cfg.VERSION}'),
        StringStruct(u'InternalName', u'{cfg.INTERNAL_NAME}'),
        StringStruct(u'LegalCopyright', u'{cfg.COPYRIGHT_TEXT}'),
        StringStruct(u'LegalTrademarks', u'Método Consultoria - Suíte XP Classic'),
        StringStruct(u'OriginalFilename', u'{cfg.INTERNAL_NAME}.exe'),
        StringStruct(u'ProductName', u'{cfg.APP_NAME}'),
        StringStruct(u'ProductVersion', u'{cfg.VERSION}'),
        StringStruct(u'Comments', u'Aplicativo desktop portátil 100% offline com indexação SQLite FTS5'),
        StringStruct(u'SpecialBuild', u'Release Offline Portátil'),
        StringStruct(u'PrivateBuild', u'Build {cfg.BUILD_DATE}'),
        StringStruct(u'Author', u'{cfg.AUTHOR}'),
        StringStruct(u'Developer', u'{cfg.AUTHOR}'),
        StringStruct(u'Publisher', u'{cfg.ORGANIZATION}'),
        StringStruct(u'Department', u'Engenharia de Software, Dados & Estatística'),
        StringStruct(u'Contact', u'{cfg.WHATSAPP}'),
        StringStruct(u'SupportEmail', u'{cfg.EMAIL}'),
        StringStruct(u'Website', u'{cfg.WEBSITE}'),
        StringStruct(u'SupportURL', u'{cfg.WEBSITE}'),
        StringStruct(u'GitHub', u'{cfg.GITHUB}'),
        StringStruct(u'Location', u'{cfg.LOCATION}'),
        StringStruct(u'Category', u'Gestão Documental & Preservação Digital'),
        StringStruct(u'Architecture', u'x64'),
        StringStruct(u'Compiler', u'Python 3.12 + PyInstaller'),
        StringStruct(u'License', u'Proprietária - Uso Autorizado'),
        StringStruct(u'BuildDate', u'{cfg.BUILD_DATE}'),
        StringStruct(u'BuildNumber', u'2026.1'),
        StringStruct(u'ReleaseChannel', u'Stable'),
        StringStruct(u'ProjectCode', u'MC-XP-BIB-2026'),
        StringStruct(u'OriginalProject', u'Suíte XP Classic'),
        StringStruct(u'DocumentationURL', u'{cfg.WEBSITE}')])
      ]),
    VarFileInfo([VarStruct(u'Translation', [1046, 1200])])
  ]
)
"""
    (RAIZ / "version_info.txt").write_text(version_info, encoding="utf-8")

    # 3. app.manifest
    app_manifest = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
  <assemblyIdentity
    version="{cfg.VERSION}"
    processorArchitecture="*"
    name="MetodoConsultoria.SuiteXP.{cfg.INTERNAL_NAME}"
    type="win32"
  />
  <description>{cfg.APP_NAME} - Gestor Offline e Classificador Autônomo de Acervo</description>
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v3">
    <security>
      <requestedPrivileges>
        <requestedExecutionLevel level="asInvoker" uiAccess="false"/>
      </requestedPrivileges>
    </security>
  </trustInfo>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1">
    <application>
      <!-- Windows 10 e Windows 11 -->
      <supportedOS Id="{{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}}"/>
    </application>
  </compatibility>
  <application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
      <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true</dpiAware>
    </windowsSettings>
  </application>
</assembly>
"""
    (RAIZ / "app.manifest").write_text(app_manifest, encoding="utf-8")

    # 4. LICENSE.txt, README.txt, CHANGELOG.txt, BUILD_INFO.txt
    (RAIZ / "LICENSE.txt").write_text(
        f"{cfg.APP_NAME} — Versão {cfg.VERSION}\n"
        f"{cfg.COPYRIGHT_TEXT}\n"
        f"Organização: {cfg.ORGANIZATION}\n"
        f"Site: {cfg.WEBSITE} | E-mail: {cfg.EMAIL} | WhatsApp: {cfg.WHATSAPP}\n\n"
        "TERMOS DE USO E AUTONOMIA DIGITAL:\n"
        "1. Este software é propriedade intelectual de Philipe Sampaio Lima.\n"
        "2. O usuário mantém propriedade integral e perpétua sobre todos os arquivos,\n"
        "   bancos de dados SQLite, fichamentos e backups armazenados localmente.\n"
        "3. Componentes de terceiros incorporados seguem suas respectivas licenças\n"
        "   (PSF License para Python, AGPL/OSS para PyMuPDF, MIT para openpyxl e python-docx).\n",
        encoding="utf-8",
    )

    (RAIZ / "README.txt").write_text(
        f"====================================================================\n"
        f"  {cfg.APP_NAME} (v{cfg.VERSION}) — SUÍTE XP CLASSIC\n"
        f"  {cfg.ORGANIZATION}\n"
        f"====================================================================\n\n"
        f"Autor: {cfg.AUTHOR}\n"
        f"Site: {cfg.WEBSITE}\n"
        f"GitHub: {cfg.GITHUB}\n"
        f"Instagram: {cfg.INSTAGRAM_PRO} | {cfg.INSTAGRAM_PESSOAL}\n"
        f"WhatsApp: {cfg.WHATSAPP} | E-mail: {cfg.EMAIL}\n\n"
        "1. EXECUÇÃO PORTÁTIL (SEM INSTALAÇÃO):\n"
        "   - Copie biblioteca_xp.exe para qualquer pasta, HD externo ou pendrive.\n"
        "   - Suporta caminhos com espaços e acentuação.\n"
        "   - Cria automaticamente /Data/Acervo, /Data/Entrada_Autonoma, /Backups, /Exports e /Logs.\n\n"
        "2. ORGANIZAÇÃO AUTÔNOMA DE DOCUMENTOS:\n"
        "   - Clique em 'Importar Arquivos' ou 'Varrer Pasta Inteira' para catalogar PDFs, DOCX, EPUB, TXT e MD.\n"
        "   - O motor offline calcula o hash SHA-256 (evitando duplicatas) e distribui automaticamente nas pastas:\n"
        "     * Artigos_Cientificos\n"
        "     * Livros_e_Manuais_Longos\n"
        "     * Manuais_Tecnicos_e_Datasheets (ESP32, datasheets, normas técnicas)\n"
        "     * Documentos_Institucionais_e_Oficios\n"
        "     * Recortes_e_Notas_Rapidas\n"
        "     * Nao_Identificados_OCR_Pendente\n\n"
        "3. COMPILAÇÃO A PARTIR DO CÓDIGO-FONTE:\n"
        "   - Execute 'gerar_artefatos_build.py' e em seguida 'build_exe.bat'.\n",
        encoding="utf-8",
    )

    (RAIZ / "CHANGELOG.txt").write_text(
        f"HISTÓRICO DE VERSÕES — {cfg.APP_NAME}\n\n"
        f"[{cfg.VERSION}] - {cfg.BUILD_DATE}\n"
        "- Lançamento inicial da Suíte XP Classic.\n"
        "- Classificador autônomo offline em 6 categorias estruturais.\n"
        "- Deduplicação via SHA-256 e persistência SQLite com índice FTS5.\n"
        "- Gerador de referência ABNT NBR 6023, editor de fichamentos e exportação XLSX/BibTeX.\n"
        "- Sistema de backup íntegro com manifesto SHA256SUMS.txt.\n",
        encoding="utf-8",
    )

    (RAIZ / "BUILD_INFO.txt").write_text(
        f"BUILD_INFO — {cfg.APP_NAME}\n"
        f"Versão: {cfg.VERSION}\n"
        f"Data de Geração: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Desenvolvedor: {cfg.AUTHOR}\n"
        f"Organização: {cfg.ORGANIZATION}\n"
        f"Artefatos: version_info.txt, app.manifest, requirements.txt, sbom_cyclonedx.json\n",
        encoding="utf-8",
    )

    # 5. SBOM CycloneDX
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "component": {
                "type": "application",
                "name": cfg.INTERNAL_NAME,
                "version": cfg.VERSION,
                "publisher": cfg.ORGANIZATION,
            },
        },
        "components": [
            {"type": "library", "name": "PyMuPDF", "version": "1.24.14", "licenses": [{"license": {"id": "AGPL-3.0-only"}}]},
            {"type": "library", "name": "openpyxl", "version": "3.1.5", "licenses": [{"license": {"id": "MIT"}}]},
            {"type": "library", "name": "python-docx", "version": "1.1.2", "licenses": [{"license": {"id": "MIT"}}]},
        ],
    }
    (RAIZ / "Documentation" / "sbom_cyclonedx.json").write_text(
        json.dumps(sbom, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 6. build_exe.bat (ASCII puro com cd /d "%~dp0" para não fechar no CMD)
    build_bat = f"""@echo off
cd /d "%~dp0"
title Compilacao Oficial - {cfg.APP_NAME} v{cfg.VERSION}

echo ============================================================================
echo   COMPILANDO {cfg.APP_NAME} ({cfg.INTERNAL_NAME}.exe) - MODO PORTATIL OFFLINE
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
if exist "{cfg.INTERNAL_NAME}.spec" del /f /q "{cfg.INTERNAL_NAME}.spec"

echo [3/5] Compilando executavel com PyInstaller (--onefile --windowed)...
python -m PyInstaller --noconfirm --onefile --windowed --clean ^
    --name "{cfg.INTERNAL_NAME}" ^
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
if not exist "dist\{cfg.INTERNAL_NAME}.exe" (
    echo [ERRO] Executavel nao foi gerado em dist\.
    pause
    exit /b 1
)

copy /y "LICENSE.txt" "dist\" >nul
copy /y "README.txt" "dist\" >nul
copy /y "CHANGELOG.txt" "dist\" >nul
copy /y "BUILD_INFO.txt" "dist\" >nul

powershell -Command "Get-FileHash 'dist\{cfg.INTERNAL_NAME}.exe','dist\LICENSE.txt','dist\README.txt' -Algorithm SHA256 | ForEach-Object {{ $_.Hash + ' *' + (Split-Path $_.Path -Leaf) }} | Out-File -Encoding utf8 'dist\SHA256SUMS.txt'"

echo [5/5] Compilacao concluida com sucesso!
echo Executavel pronto em: dist\{cfg.INTERNAL_NAME}.exe
echo Hashes registrados em: dist\SHA256SUMS.txt
echo.
pause
"""
    (RAIZ / "build_exe.bat").write_text(build_bat, encoding="ascii", errors="ignore")
    print("[OK] Todos os artefatos de build, PE metadata, manifesto, SBOM e build_exe.bat foram gerados.")


if __name__ == "__main__":
    gerar_todos_artefatos()

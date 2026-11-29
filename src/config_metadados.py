# -*- coding: utf-8 -*-
"""
Módulo de Configuração, Paleta XP Classic e Metadados de Autoria.
Biblioteca XP - Método Consultoria
"""

import os
import sys
from pathlib import Path

APP_NAME = "Biblioteca XP"
INTERNAL_NAME = "biblioteca_xp"
VERSION = "1.0.0.2026"
VERSION_TUPLE = (1, 0, 0, 2026)
BUILD_DATE = "2026-11-29"

AUTHOR = "Philipe Sampaio Lima"
ACADEMIC_CREDENTIALS = (
    "Bacharel em Administração | Especialista em Estatística | "
    "Mestre em Engenharia de Computação e Sistemas (UEMA)"
)
ORGANIZATION = "Método Consultoria — Engenharia de Software, Dados & Estatística"
LOCATION = "São Luís, Maranhão, Brasil"
EMAIL = "ph465drive@gmail.com"
WHATSAPP = "+55 (98) 98250-6920"
WEBSITE = "https://portal.mconsult.ia.br/"
GITHUB = "https://github.com/oldboy465"
INSTAGRAM_PRO = "@cienciaegestaoph"
INSTAGRAM_PESSOAL = "@philipe.sl"
COPYRIGHT_TEXT = "Copyright © 2026 Philipe Sampaio Lima. Todos os direitos reservados."
LICENSE_SUMMARY = (
    "Propriedade intelectual do desenvolvedor. Uso autorizado conforme licença "
    "distribuída com o aplicativo (LICENSE.txt)."
)

# Paleta Obrigatória Windows XP Classic / Luna Azul
XP_BG = "#ECE9D8"
XP_PANEL = "#F5F4EA"
XP_BLUE_DARK = "#0054E3"
XP_BLUE_LIGHT = "#3D95FF"
XP_BLUE_SOFT = "#D6DFF7"
XP_BORDER = "#7F9DB9"
XP_GREEN = "#2E8B57"
XP_STATUS_BG = "#E3DFCE"
XP_TEXT = "#000000"
XP_WHITE = "#FFFFFF"
XP_WARN = "#B22222"

FONT_UI = ("Tahoma", 9)
FONT_UI_BOLD = ("Tahoma", 9, "bold")
FONT_TITLE = ("Tahoma", 11, "bold")
FONT_SUBTITLE = ("Tahoma", 8)
FONT_MONO = ("Consolas", 9)

CATEGORIAS_ACERVO = {
    "ARTIGOS": "Artigos_Cientificos",
    "LIVROS": "Livros_e_Manuais_Longos",
    "MANUAIS_TECNICOS": "Manuais_Tecnicos_e_Datasheets",
    "DOCUMENTOS": "Documentos_Institucionais_e_Oficios",
    "RECORTES": "Recortes_e_Notas_Rapidas",
    "NAO_IDENTIFICADOS": "Nao_Identificados_OCR_Pendente",
}

ROTULOS_CATEGORIAS = {
    "ARTIGOS": "Artigos Científicos & Periódicos",
    "LIVROS": "Livros, Teses & Obras Extensas",
    "MANUAIS_TECNICOS": "Manuais Técnicos, Datasheets & Hardware",
    "DOCUMENTOS": "Documentos Institucionais, Editais & Ofícios",
    "RECORTES": "Recortes, Apostilas Curtas & Notas",
    "NAO_IDENTIFICADOS": "Não Identificados / Sem Camada de Texto (OCR)",
}

EXTENSOES_SUPORTADAS = {".pdf", ".txt", ".md", ".docx", ".epub"}


def obter_diretorio_base() -> Path:
    """Retorna o diretório portátil raiz independente do working directory."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def obter_recurso_interno(rel_path: str) -> Path:
    """Resolve recursos embutidos no PyInstaller (_MEIPASS) ou em modo fonte."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return obter_diretorio_base() / rel_path


def garantir_estrutura_portatil() -> dict:
    """Cria a árvore de diretórios portáteis apenas quando necessário."""
    raiz = obter_diretorio_base()
    pastas = {
        "raiz": raiz,
        "data": raiz / "Data",
        "acervo": raiz / "Data" / "Acervo",
        "entrada": raiz / "Data" / "Entrada_Autonoma",
        "config": raiz / "Config",
        "logs": raiz / "Logs",
        "backups": raiz / "Backups",
        "exports": raiz / "Exports",
        "docs": raiz / "Documentation",
    }
    for p in pastas.values():
        p.mkdir(parents=True, exist_ok=True)

    for subpasta in CATEGORIAS_ACERVO.values():
        (pastas["acervo"] / subpasta).mkdir(parents=True, exist_ok=True)

    return pastas
# -*- coding: utf-8 -*-
"""
Janelas Modais XP Classic: Sobre / Autoria e Diagnóstico Técnico & Integridade.
Biblioteca XP - Método Consultoria
"""

import platform
import shutil
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox

from src import config_metadados as cfg
from src.classificador_autonomo import DOCX_DISPONIVEL, PYMUPDF_DISPONIVEL
from src.exportador_backup import OPENPYXL_DISPONIVEL


def _abrir_link_opcional(url: str) -> None:
    if messagebox.askyesno(
        "Acesso Externo Opcional",
        f"Este recurso é totalmente opcional e requer conexão com a internet.\n\nDeseja abrir:\n{url}?",
    ):
        webbrowser.open(url)


def abrir_janela_sobre(parent: tk.Tk | tk.Toplevel) -> None:
    win = tk.Toplevel(parent)
    win.title(f"Sobre — {cfg.APP_NAME}")
    win.configure(bg=cfg.XP_BG)
    win.resizable(False, False)
    win.transient(parent)
    win.grab_set()

    # Barra Superior Estilo Windows XP Luna
    topo = tk.Frame(win, bg=cfg.XP_BLUE_DARK, height=54)
    topo.pack(fill="x")
    topo.pack_propagate(False)
    tk.Label(
        topo,
        text=f"  {cfg.APP_NAME}  —  Versão {cfg.VERSION}",
        bg=cfg.XP_BLUE_DARK,
        fg=cfg.XP_WHITE,
        font=cfg.FONT_TITLE,
        anchor="w",
    ).pack(fill="x", pady=(8, 0))
    tk.Label(
        topo,
        text="   Suíte XP Classic • Gestão Autônoma e Preservação Offline de Acervo",
        bg=cfg.XP_BLUE_DARK,
        fg=cfg.XP_BLUE_SOFT,
        font=cfg.FONT_SUBTITLE,
        anchor="w",
    ).pack(fill="x")

    corpo = tk.Frame(win, bg=cfg.XP_BG, padx=14, pady=12)
    corpo.pack(fill="both", expand=True)

    grupo = tk.LabelFrame(
        corpo,
        text=" Autoria, Instituição & Propriedade Intelectual ",
        bg=cfg.XP_PANEL,
        fg=cfg.XP_BLUE_DARK,
        font=cfg.FONT_UI_BOLD,
        padx=10,
        pady=8,
    )
    grupo.pack(fill="x", pady=(0, 8))

    info_linhas = [
        ("Desenvolvedor:", cfg.AUTHOR),
        ("Formação:", cfg.ACADEMIC_CREDENTIALS),
        ("Organização:", cfg.ORGANIZATION),
        ("Localidade:", cfg.LOCATION),
        ("E-mail:", cfg.EMAIL),
        ("WhatsApp:", cfg.WHATSAPP),
        ("Instagram:", f"{cfg.INSTAGRAM_PRO}  |  {cfg.INSTAGRAM_PESSOAL}"),
        ("Compilação:", f"{cfg.BUILD_DATE} | Python {platform.python_version()}"),
        ("Bibliotecas:", "Tkinter/ttk, SQLite3 (FTS5), PyMuPDF, openpyxl, python-docx"),
        ("Copyright:", cfg.COPYRIGHT_TEXT),
        ("Licença:", cfg.LICENSE_SUMMARY),
    ]

    for rotulo, valor in info_linhas:
        linha = tk.Frame(grupo, bg=cfg.XP_PANEL)
        linha.pack(fill="x", pady=1)
        tk.Label(
            linha, text=rotulo, width=14, anchor="w", bg=cfg.XP_PANEL, fg=cfg.XP_TEXT, font=cfg.FONT_UI_BOLD
        ).pack(side="left")
        tk.Label(
            linha, text=valor, anchor="w", justify="left", wraplength=440,
            bg=cfg.XP_PANEL, fg=cfg.XP_TEXT, font=cfg.FONT_UI
        ).pack(side="left", fill="x")

    # Links opcionais
    barra_links = tk.Frame(corpo, bg=cfg.XP_BG)
    barra_links.pack(fill="x", pady=(4, 8))
    tk.Button(
        barra_links,
        text="Site Oficial (portal.mconsult.ia.br)",
        font=cfg.FONT_UI,
        bg=cfg.XP_PANEL,
        relief="raised",
        command=lambda: _abrir_link_opcional(cfg.WEBSITE),
    ).pack(side="left", padx=(0, 6))
    tk.Button(
        barra_links,
        text="GitHub (oldboy465)",
        font=cfg.FONT_UI,
        bg=cfg.XP_PANEL,
        relief="raised",
        command=lambda: _abrir_link_opcional(cfg.GITHUB),
    ).pack(side="left")
    tk.Button(
        barra_links,
        text="Fechar",
        width=12,
        font=cfg.FONT_UI_BOLD,
        bg=cfg.XP_BLUE_SOFT,
        relief="raised",
        command=win.destroy,
    ).pack(side="right")


def abrir_janela_diagnostico(parent: tk.Tk | tk.Toplevel, pastas: dict, total_docs: int) -> None:
    win = tk.Toplevel(parent)
    win.title(f"Informações Técnicas & Integridade — {cfg.APP_NAME}")
    win.configure(bg=cfg.XP_BG)
    win.geometry("640x430")
    win.transient(parent)
    win.grab_set()

    topo = tk.Frame(win, bg=cfg.XP_BLUE_DARK, height=40)
    topo.pack(fill="x")
    topo.pack_propagate(False)
    tk.Label(
        topo,
        text="  Diagnóstico Técnico, Portabilidade e Dependências Offline",
        bg=cfg.XP_BLUE_DARK,
        fg=cfg.XP_WHITE,
        font=cfg.FONT_UI_BOLD,
        anchor="w",
    ).pack(fill="both", expand=True)

    uso_disco = shutil.disk_usage(str(pastas["raiz"]))
    livre_gb = uso_disco.free / (1024 ** 3)
    modo_exec = "Executável Congelado (PyInstaller)" if getattr(sys, "frozen", False) else "Código-Fonte Python"

    relatorio = [
        f"Aplicativo            : {cfg.APP_NAME} ({cfg.INTERNAL_NAME})",
        f"Versão                : {cfg.VERSION}",
        f"Arquitetura / SO      : {platform.machine()} | {platform.system()} {platform.release()}",
        f"Modo de Execução      : {modo_exec}",
        f"Diretório Portátil    : {pastas['raiz']}",
        f"Diretório do Acervo   : {pastas['acervo']}",
        f"Banco SQLite (FTS5)   : {pastas['data'] / 'biblioteca_xp.db'}",
        f"Espaço Livre em Disco : {livre_gb:.2f} GB disponíveis",
        f"Documentos Indexados  : {total_docs}",
        "-" * 72,
        "DEPENDÊNCIAS DETECTADAS (OPERANDO 100% OFFLINE):",
        f"  [OK] SQLite3 + FTS5 : {sys.modules['sqlite3'].sqlite_version}",
        f"  [{'OK' if PYMUPDF_DISPONIVEL else 'AUSENTE'}] PyMuPDF (fitz)  : Leitura e indexação de PDFs",
        f"  [{'OK' if OPENPYXL_DISPONIVEL else 'AUSENTE'}] openpyxl        : Exportação de planilhas .xlsx",
        f"  [{'OK' if DOCX_DISPONIVEL else 'AUSENTE'}] python-docx     : Leitura de arquivos .docx",
        "-" * 72,
        "ESTADO DE INTEGRIDADE: Operacional sem conexão externa.",
    ]

    txt = tk.Text(
        win,
        bg=cfg.XP_WHITE,
        fg=cfg.XP_TEXT,
        font=cfg.FONT_MONO,
        relief="sunken",
        bd=2,
        padx=8,
        pady=8,
    )
    txt.pack(fill="both", expand=True, padx=12, pady=10)
    txt.insert("1.0", "\n".join(relatorio))
    txt.config(state="disabled")

    tk.Button(
        win,
        text="Fechar",
        width=12,
        font=cfg.FONT_UI_BOLD,
        bg=cfg.XP_PANEL,
        command=win.destroy,
    ).pack(pady=(0, 10))
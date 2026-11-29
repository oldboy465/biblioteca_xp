# -*- coding: utf-8 -*-
"""
Exportação Acadêmica (XLSX, BibTeX, ABNT) e Backup Íntegro com SHA256SUMS.
Biblioteca XP - Método Consultoria
"""

import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List

try:
    import openpyxl
    OPENPYXL_DISPONIVEL = True
except ImportError:
    openpyxl = None
    OPENPYXL_DISPONIVEL = False


def exportar_bibtex(documentos: List[Dict], destino: Path) -> Path:
    linhas = [
        "% Exportado por Biblioteca XP - Método Consultoria",
        f"% Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]
    for d in documentos:
        chave = f"ref_{d['id']}_{d['sha256'][:6]}"
        tipo = "article" if d["categoria_codigo"] == "ARTIGOS" else (
            "book" if d["categoria_codigo"] == "LIVROS" else "techreport"
        )
        linhas.append(f"@{tipo}{{{chave},")
        linhas.append(f"  title = {{{d['titulo']}}},")
        if d.get("autores"):
            linhas.append(f"  author = {{{d['autores']}}},")
        if d.get("ano"):
            linhas.append(f"  year = {{{d['ano']}}},")
        if d.get("identificador_externo"):
            linhas.append(f"  note = {{{d['identificador_externo']}}},")
        linhas.append(f"  keywords = {{{d.get('palavras_chave', '')}}}")
        linhas.append("}")
        linhas.append("")

    destino.write_text("\n".join(linhas), encoding="utf-8")
    return destino


def exportar_planilha_xlsx(documentos: List[Dict], destino: Path) -> Path:
    if not OPENPYXL_DISPONIVEL or openpyxl is None:
        raise RuntimeError("Biblioteca openpyxl não disponível neste ambiente.")
    wb = openpyxl.Workbook()
    ws = wb.active
    if ws is None:
        ws = wb.create_sheet(title="Catalogo_Biblioteca_XP")
    ws.title = "Catalogo_Biblioteca_XP"
    cabecalho = [
        "ID", "Categoria", "Título", "Autores", "Ano", "Páginas",
        "Identificador", "Palavras-Chave", "Citação ABNT", "Fichamento",
        "Caminho Relativo", "SHA-256", "Data Cadastro",
    ]
    ws.append(cabecalho)
    for d in documentos:
        ws.append([
            d["id"], d["categoria_pasta"], d["titulo"], d.get("autores", ""),
            d.get("ano", ""), d.get("paginas", 0), d.get("identificador_externo", ""),
            d.get("palavras_chave", ""), d.get("citacao_abnt", ""), d.get("fichamento", ""),
            d["caminho_relativo"], d["sha256"], d["data_cadastro"],
        ])
    wb.save(str(destino))
    return destino


def gerar_backup_integro(
    caminho_db: Path, raiz_acervo: Path, dir_backups: Path
) -> Path:
    """Cria snapshot do SQLite + manifesto SHA256SUMS.txt de todo o acervo físico."""
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    pasta_bkp = dir_backups / f"Backup_BibliotecaXP_{carimbo}"
    pasta_bkp.mkdir(parents=True, exist_ok=True)

    # Cópia segura do banco SQLite
    shutil.copy2(str(caminho_db), str(pasta_bkp / "biblioteca_xp.db"))

    # Manifesto de hashes SHA-256 de todos os arquivos do acervo
    linhas_hash = [
        f"# SHA256SUMS - Biblioteca XP Backup ({carimbo})",
        "# Formato: <SHA256> *<caminho_relativo>",
        "",
    ]
    total_arquivos = 0
    for arq in sorted(raiz_acervo.rglob("*")):
        if arq.is_file():
            h = hashlib.sha256()
            with open(arq, "rb") as f:
                for bloco in iter(lambda: f.read(65536), b""):
                    h.update(bloco)
            rel = arq.relative_to(raiz_acervo).as_posix()
            linhas_hash.append(f"{h.hexdigest()} *{rel}")
            total_arquivos += 1

    (pasta_bkp / "SHA256SUMS.txt").write_text("\n".join(linhas_hash), encoding="utf-8")
    (pasta_bkp / "RESUMO_BACKUP.txt").write_text(
        f"Backup gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Arquivos verificados no acervo: {total_arquivos}\n"
        f"Banco de dados preservado: biblioteca_xp.db\n",
        encoding="utf-8",
    )
    return pasta_bkp
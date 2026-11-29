# -*- coding: utf-8 -*-
"""
Motor Offline de Extração Textual, Classificação Heurística e Organização Autônoma.
Biblioteca XP - Método Consultoria
"""

import hashlib
import re
import shutil
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Tuple

from src.config_metadados import CATEGORIAS_ACERVO

try:
    import fitz  # PyMuPDF
    PYMUPDF_DISPONIVEL = True
except ImportError:
    fitz = None
    PYMUPDF_DISPONIVEL = False

try:
    import docx as python_docx
    DOCX_DISPONIVEL = True
except ImportError:
    python_docx = None
    DOCX_DISPONIVEL = False


REGRAS_DOMINIO = {
    "MANUAIS_TECNICOS": [
        r"\bdatasheet\b", r"\besp32\b", r"\besp8266\b", r"\bpinout\b", r"\bgpio\b",
        r"\buart\b", r"\bi2c\b", r"\bspi\b", r"\bpwm\b", r"\bmicrocontroller\b",
        r"\bschematic\b", r"\bdiagrama de blocos\b", r"\bmanual t[eé]cnico\b",
        r"\buser manual\b", r"\breference manual\b", r"\bregister\b", r"\bvoltage\b",
        r"\bfirmware\b", r"\bapi reference\b", r"\biso\s*\d+\b", r"\bnbr\s*\d+\b",
        r"\bpython\b", r"\bsql\b", r"\blinux\b", r"\bcircuit\b", r"\bsensor\b",
    ],
    "ARTIGOS": [
        r"\babstract\b", r"\bresumo\b", r"\bpalavras-chave\b", r"\bkeywords\b",
        r"\bdoi\s*[:/]\s*10\.\d{4,9}", r"\bissn\b", r"\brefer[eê]ncias bibliogr[aá]ficas\b",
        r"\bmetodologia\b", r"\bintrodu[cç][aã]o\b", r"\bconclus[aã]o\b",
        r"\bjournal\b", r"\bproceedings\b", r"\bvolume\b", r"\bartigo\b",
        r"\bregress[aã]o\b", r"\bhip[oó]tese\b", r"\bamostra\b",
    ],
    "LIVROS": [
        r"\bisbn\b", r"\bsum[aá]rio\b", r"\bcap[ií]tulo\s+(1|i|um)\b",
        r"\bpref[aá]cio\b", r"\beditora\b", r"\bedi[cç][aã]o\b",
        r"\btodos os direitos reservados\b", r"\bficha catalogr[aá]fica\b",
        r"\bdisserta[cç][aã]o\b", r"\btese de doutorado\b", r"\bmonografia\b",
    ],
    "DOCUMENTOS": [
        r"\bportaria\b", r"\bresolu[cç][aã]o\b", r"\bedital\b", r"\bof[ií]cio\b",
        r"\bprocesso\s+n[º°o]\b", r"\bcontrato\b", r"\btermo de refer[eê]ncia\b",
        r"\bnota or[cç]ament[aá]ria\b", r"\bnota de empenho\b", r"\bdecreto\b",
        r"\bata de reuni[aã]o\b", r"\bcertid[aã]o\b", r"\bcomprovante\b",
        r"\brelat[oó]rio de gest[aã]o\b", r"\buniversidade\b", r"\bproplad\b",
    ],
}


def calcular_sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def sanitizar_nome_arquivo(nome: str, max_len: int = 90) -> str:
    nome_norm = unicodedata.normalize("NFKD", nome)
    nome_limpo = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nome_norm)
    nome_limpo = re.sub(r"\s+", " ", nome_limpo).strip(" ._")
    if not nome_limpo:
        nome_limpo = "documento_sem_titulo"
    return nome_limpo[:max_len]


def extrair_conteudo_arquivo(caminho: Path) -> Dict[str, Any]:
    """Extrai texto, número de páginas e metadados nativos totalmente offline."""
    ext = caminho.suffix.lower()
    resultado: Dict[str, Any] = {
        "texto": "",
        "paginas": 0,
        "titulo_meta": "",
        "autor_meta": "",
        "palavras_meta": "",
    }

    if ext == ".pdf":
        if not PYMUPDF_DISPONIVEL or fitz is None:
            raise RuntimeError(
                "PyMuPDF (fitz) não está instalado. Execute build_exe.bat ou instale PyMuPDF."
            )
        with fitz.open(str(caminho)) as doc:
            resultado["paginas"] = len(doc)
            meta = doc.metadata or {}
            resultado["titulo_meta"] = (meta.get("title") or "").strip()
            resultado["autor_meta"] = (meta.get("author") or "").strip()
            resultado["palavras_meta"] = (meta.get("keywords") or "").strip()

            textos = []
            # Extrai até 40 páginas iniciais + 10 finais para indexação veloz e precisa
            total = len(doc)
            indices = list(range(min(total, 40)))
            if total > 45:
                indices.extend(range(total - 5, total))
            for idx in indices:
                try:
                    textos.append(doc[idx].get_text("text"))
                except Exception:
                    continue
            resultado["texto"] = "\n".join(textos)

    elif ext == ".docx":
        if DOCX_DISPONIVEL and python_docx is not None:
            d = python_docx.Document(str(caminho))
            resultado["texto"] = "\n".join(p.text for p in d.paragraphs if p.text.strip())
            resultado["paginas"] = max(1, len(resultado["texto"]) // 2200)
            props = d.core_properties
            resultado["titulo_meta"] = (props.title or "").strip()
            resultado["autor_meta"] = (props.author or "").strip()
            resultado["palavras_meta"] = (props.keywords or "").strip()
        else:
            with zipfile.ZipFile(caminho, "r") as z:
                xml_data = z.read("word/document.xml")
                root = ET.fromstring(xml_data)
                textos = [elem.text for elem in root.iter() if elem.text]
                resultado["texto"] = " ".join(textos)
                resultado["paginas"] = max(1, len(resultado["texto"]) // 2200)

    elif ext == ".epub":
        with zipfile.ZipFile(caminho, "r") as z:
            textos = []
            for nome in z.namelist():
                if nome.lower().endswith((".xhtml", ".html", ".htm")):
                    raw = z.read(nome).decode("utf-8", errors="ignore")
                    limpo = re.sub(r"<[^>]+>", " ", raw)
                    textos.append(limpo)
            resultado["texto"] = "\n".join(textos)
            resultado["paginas"] = max(1, len(resultado["texto"]) // 2000)

    elif ext in {".txt", ".md"}:
        conteudo = caminho.read_text(encoding="utf-8", errors="replace")
        resultado["texto"] = conteudo
        resultado["paginas"] = max(1, len(conteudo) // 2500)

    return resultado


def inferir_titulo_e_identificadores(
    caminho: Path, texto: str, titulo_meta: str
) -> Tuple[str, str, str]:
    """Infere título limpo, ano de publicação e DOI/ISBN quando presentes."""
    amostra = texto[:6000]

    # Identificador externo (DOI ou ISBN)
    ident = ""
    m_doi = re.search(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b", amostra)
    if m_doi:
        ident = f"DOI: {m_doi.group(1).rstrip('.,)')}"
    else:
        m_isbn = re.search(r"\bISBN(?:-1[03])?:?\s*([0-9X\-]{10,17})\b", amostra, re.I)
        if m_isbn:
            ident = f"ISBN: {m_isbn.group(1)}"

    # Ano provável
    anos = re.findall(r"\b(19[89]\d|20[0-2]\d)\b", amostra)
    ano = anos[0] if anos else ""

    # Título
    titulo = titulo_meta
    if not titulo or len(titulo) < 4 or titulo.lower().startswith(("microsoft word", "untitled", "document")):
        linhas = [l.strip() for l in amostra.splitlines() if 6 <= len(l.strip()) <= 140]
        candidatas = [
            l for l in linhas[:15]
            if not re.match(r"^(p[aá]gina|page|\d+|http|www\.|issn|isbn|doi)", l, re.I)
        ]
        titulo = candidatas[0] if candidatas else caminho.stem.replace("_", " ").replace("-", " ")

    return titulo[:220], ano, ident


def classificar_documento(
    caminho: Path, texto: str, paginas: int, titulo: str
) -> Tuple[str, float, str]:
    """
    Classifica autonomamente o documento em uma das 6 categorias estruturais.
    Retorna: (categoria_codigo, confianca_0_a_1, motivo_explicativo)
    """
    texto_limpo = re.sub(r"\s+", " ", texto).strip()
    ext = caminho.suffix.lower()

    # 1. PDF sem texto extraível -> provável digitalização/imagem
    if ext == ".pdf" and len(texto_limpo) < 80:
        return (
            "NAO_IDENTIFICADOS",
            0.95,
            f"PDF com apenas {len(texto_limpo)} caracteres extraíveis (possível documento digitalizado sem OCR).",
        )

    corpus = f"{caminho.stem} {titulo} {texto_limpo[:12000]}".lower()
    pontuacoes: Dict[str, int] = {k: 0 for k in REGRAS_DOMINIO}

    for categoria, padroes in REGRAS_DOMINIO.items():
        for pat in padroes:
            matches = len(re.findall(pat, corpus, flags=re.I))
            if matches:
                pontuacoes[categoria] += min(matches, 4)

    # Ajustes estruturais por extensão de páginas
    if paginas >= 65:
        if pontuacoes["MANUAIS_TECNICOS"] >= 4:
            pontuacoes["MANUAIS_TECNICOS"] += 5
        else:
            pontuacoes["LIVROS"] += 6
    elif 6 <= paginas <= 35:
        if pontuacoes["ARTIGOS"] >= 3:
            pontuacoes["ARTIGOS"] += 4
    elif 1 <= paginas <= 5 and max(pontuacoes.values()) < 3:
        return (
            "RECORTES",
            0.78,
            f"Documento curto ({paginas} pág.) sem estrutura formal de artigo, manual ou ato administrativo.",
        )

    melhor_cat = max(pontuacoes, key=lambda k: pontuacoes[k])
    maior_pts = pontuacoes[melhor_cat]

    if maior_pts <= 1:
        if paginas >= 45:
            return ("LIVROS", 0.65, f"Obra extensa ({paginas} páginas) classificada como livro/apostila longa.")
        if paginas <= 5:
            return ("RECORTES", 0.68, f"Material breve ({paginas} páginas) classificado como recorte/nota.")
        return ("NAO_IDENTIFICADOS", 0.55, "Baixa densidade de marcadores semânticos para classificação automática.")

    confianca = min(0.98, 0.55 + (maior_pts * 0.04))
    motivo = (
        f"Score={maior_pts} pts ({paginas} págs.) | "
        f"Técnico={pontuacoes['MANUAIS_TECNICOS']}, Artigo={pontuacoes['ARTIGOS']}, "
        f"Livro={pontuacoes['LIVROS']}, Doc={pontuacoes['DOCUMENTOS']}."
    )
    return melhor_cat, round(confianca, 2), motivo


def gerar_citacao_abnt(autores: str, titulo: str, ano: str, ident: str) -> str:
    autor_fmt = autores.strip().upper() if autores.strip() else "AUTOR NÃO IDENTIFICADO"
    ano_fmt = ano.strip() if ano.strip() else "s.d."
    extra = f" {ident}." if ident else ""
    return f"{autor_fmt}. {titulo.strip()}. {ano_fmt}.{extra}"


def organizar_arquivo_no_acervo(
    origem: Path,
    raiz_acervo: Path,
    categoria_codigo: str,
    titulo: str,
    sha256: str,
    copiar_em_vez_de_mover: bool = True,
) -> Tuple[Path, str]:
    """
    Salva o arquivo na pasta correspondente sem risco de sobrescrita.
    Retorna (caminho_destino_absoluto, caminho_relativo_acervo).
    """
    pasta_cat = CATEGORIAS_ACERVO[categoria_codigo]
    dir_destino = raiz_acervo / pasta_cat
    dir_destino.mkdir(parents=True, exist_ok=True)

    base_nome = sanitizar_nome_arquivo(titulo)
    ext = origem.suffix.lower()
    nome_final = f"{base_nome}_{sha256[:8]}{ext}"
    destino = dir_destino / nome_final

    if not destino.exists():
        if copiar_em_vez_de_mover:
            shutil.copy2(str(origem), str(destino))
        else:
            shutil.move(str(origem), str(destino))

    relativo = f"{pasta_cat}/{nome_final}"
    return destino, relativo
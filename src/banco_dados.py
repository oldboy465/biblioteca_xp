# -*- coding: utf-8 -*-
"""
Persistência SQLite com Índice Full-Text (FTS5) e Auditoria de Integridade.
Biblioteca XP - Método Consultoria
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class GerenciadorBanco:
    def __init__(self, caminho_db: Path):
        self.caminho_db = Path(caminho_db)
        self.caminho_db.parent.mkdir(parents=True, exist_ok=True)
        self._inicializar_esquema()

    def _conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.caminho_db), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _inicializar_esquema(self) -> None:
        with self._conectar() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS documentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sha256 TEXT NOT NULL UNIQUE,
                    titulo TEXT NOT NULL,
                    autores TEXT DEFAULT '',
                    ano TEXT DEFAULT '',
                    categoria_codigo TEXT NOT NULL,
                    categoria_pasta TEXT NOT NULL,
                    nome_arquivo TEXT NOT NULL,
                    caminho_relativo TEXT NOT NULL,
                    extensao TEXT NOT NULL,
                    paginas INTEGER DEFAULT 0,
                    tamanho_bytes INTEGER DEFAULT 0,
                    identificador_externo TEXT DEFAULT '',
                    palavras_chave TEXT DEFAULT '',
                    resumo TEXT DEFAULT '',
                    fichamento TEXT DEFAULT '',
                    citacao_abnt TEXT DEFAULT '',
                    confianca_classificacao REAL DEFAULT 0.0,
                    motivo_classificacao TEXT DEFAULT '',
                    texto_extraido TEXT DEFAULT '',
                    data_cadastro TEXT NOT NULL,
                    data_atualizacao TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_doc_categoria ON documentos(categoria_codigo);
                CREATE INDEX IF NOT EXISTS idx_doc_sha ON documentos(sha256);

                CREATE VIRTUAL TABLE IF NOT EXISTS documentos_fts USING fts5(
                    titulo,
                    autores,
                    palavras_chave,
                    resumo,
                    fichamento,
                    texto_extraido,
                    content='documentos',
                    content_rowid='id'
                );

                CREATE TRIGGER IF NOT EXISTS trg_doc_ai AFTER INSERT ON documentos BEGIN
                    INSERT INTO documentos_fts(rowid, titulo, autores, palavras_chave, resumo, fichamento, texto_extraido)
                    VALUES (new.id, new.titulo, new.autores, new.palavras_chave, new.resumo, new.fichamento, new.texto_extraido);
                END;

                CREATE TRIGGER IF NOT EXISTS trg_doc_ad AFTER DELETE ON documentos BEGIN
                    INSERT INTO documentos_fts(documentos_fts, rowid, titulo, autores, palavras_chave, resumo, fichamento, texto_extraido)
                    VALUES ('delete', old.id, old.titulo, old.autores, old.palavras_chave, old.resumo, old.fichamento, old.texto_extraido);
                END;

                CREATE TRIGGER IF NOT EXISTS trg_doc_au AFTER UPDATE ON documentos BEGIN
                    INSERT INTO documentos_fts(documentos_fts, rowid, titulo, autores, palavras_chave, resumo, fichamento, texto_extraido)
                    VALUES ('delete', old.id, old.titulo, old.autores, old.palavras_chave, old.resumo, old.fichamento, old.texto_extraido);
                    INSERT INTO documentos_fts(rowid, titulo, autores, palavras_chave, resumo, fichamento, texto_extraido)
                    VALUES (new.id, new.titulo, new.autores, new.palavras_chave, new.resumo, new.fichamento, new.texto_extraido);
                END;
                """
            )

    def buscar_por_sha256(self, sha256: str) -> Optional[Dict[str, Any]]:
        with self._conectar() as conn:
            row = conn.execute("SELECT * FROM documentos WHERE sha256 = ?", (sha256,)).fetchone()
            return dict(row) if row else None

    def inserir_documento(self, dados: Dict[str, Any]) -> int:
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            cur = conn.execute(
                """
                INSERT INTO documentos (
                    sha256, titulo, autores, ano, categoria_codigo, categoria_pasta,
                    nome_arquivo, caminho_relativo, extensao, paginas, tamanho_bytes,
                    identificador_externo, palavras_chave, resumo, fichamento,
                    citacao_abnt, confianca_classificacao, motivo_classificacao,
                    texto_extraido, data_cadastro, data_atualizacao
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dados["sha256"],
                    dados["titulo"],
                    dados.get("autores", ""),
                    dados.get("ano", ""),
                    dados["categoria_codigo"],
                    dados["categoria_pasta"],
                    dados["nome_arquivo"],
                    dados["caminho_relativo"],
                    dados["extensao"],
                    dados.get("paginas", 0),
                    dados.get("tamanho_bytes", 0),
                    dados.get("identificador_externo", ""),
                    dados.get("palavras_chave", ""),
                    dados.get("resumo", ""),
                    dados.get("fichamento", ""),
                    dados.get("citacao_abnt", ""),
                    dados.get("confianca_classificacao", 0.0),
                    dados.get("motivo_classificacao", ""),
                    dados.get("texto_extraido", ""),
                    agora,
                    agora,
                ),
            )
            return int(cur.lastrowid or 0)

    def atualizar_metadados_fichamento(
        self,
        doc_id: int,
        titulo: str,
        autores: str,
        ano: str,
        categoria_codigo: str,
        categoria_pasta: str,
        caminho_relativo: str,
        nome_arquivo: str,
        identificador_externo: str,
        palavras_chave: str,
        resumo: str,
        fichamento: str,
        citacao_abnt: str,
    ) -> None:
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            conn.execute(
                """
                UPDATE documentos
                SET titulo = ?, autores = ?, ano = ?, categoria_codigo = ?,
                    categoria_pasta = ?, caminho_relativo = ?, nome_arquivo = ?,
                    identificador_externo = ?, palavras_chave = ?, resumo = ?,
                    fichamento = ?, citacao_abnt = ?, data_atualizacao = ?
                WHERE id = ?
                """,
                (
                    titulo,
                    autores,
                    ano,
                    categoria_codigo,
                    categoria_pasta,
                    caminho_relativo,
                    nome_arquivo,
                    identificador_externo,
                    palavras_chave,
                    resumo,
                    fichamento,
                    citacao_abnt,
                    agora,
                    doc_id,
                ),
            )

    def listar_documentos(
        self,
        termo_busca: str = "",
        categoria_codigo: str = "TODOS",
        limite: int = 500,
    ) -> List[Dict[str, Any]]:
        termo = termo_busca.strip()
        with self._conectar() as conn:
            if termo:
                # Sanitização FTS5
                tokens = [
                    "".join(c for c in p if c.isalnum() or c in "-_")
                    for p in termo.split()
                ]
                tokens = [t for t in tokens if t]
                if tokens:
                    consulta_fts = " AND ".join(f'"{t}"*' for t in tokens)
                    sql = """
                        SELECT d.*
                        FROM documentos d
                        JOIN documentos_fts f ON d.id = f.rowid
                        WHERE documentos_fts MATCH ?
                    """
                    params: List[Any] = [consulta_fts]
                    if categoria_codigo != "TODOS":
                        sql += " AND d.categoria_codigo = ?"
                        params.append(categoria_codigo)
                    sql += " ORDER BY bm25(documentos_fts), d.data_cadastro DESC LIMIT ?"
                    params.append(limite)
                    try:
                        rows = conn.execute(sql, params).fetchall()
                        return [dict(r) for r in rows]
                    except sqlite3.OperationalError:
                        pass

                like = f"%{termo}%"
                sql = """
                    SELECT * FROM documentos
                    WHERE (titulo LIKE ? OR autores LIKE ? OR palavras_chave LIKE ?
                           OR resumo LIKE ? OR fichamento LIKE ? OR texto_extraido LIKE ?)
                """
                params = [like, like, like, like, like, like]
                if categoria_codigo != "TODOS":
                    sql += " AND categoria_codigo = ?"
                    params.append(categoria_codigo)
                sql += " ORDER BY data_cadastro DESC LIMIT ?"
                params.append(limite)
                return [dict(r) for r in conn.execute(sql, params).fetchall()]

            if categoria_codigo != "TODOS":
                rows = conn.execute(
                    "SELECT * FROM documentos WHERE categoria_codigo = ? ORDER BY data_cadastro DESC LIMIT ?",
                    (categoria_codigo, limite),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM documentos ORDER BY data_cadastro DESC LIMIT ?",
                    (limite,),
                ).fetchall()
            return [dict(r) for r in rows]

    def obter_por_id(self, doc_id: int) -> Optional[Dict[str, Any]]:
        with self._conectar() as conn:
            row = conn.execute("SELECT * FROM documentos WHERE id = ?", (doc_id,)).fetchone()
            return dict(row) if row else None

    def excluir_documento(self, doc_id: int) -> None:
        with self._conectar() as conn:
            conn.execute("DELETE FROM documentos WHERE id = ?", (doc_id,))

    def estatisticas_acervo(self) -> Tuple[int, int, Dict[str, int]]:
        with self._conectar() as conn:
            total = conn.execute("SELECT COUNT(*) FROM documentos").fetchone()[0]
            bytes_totais = conn.execute(
                "SELECT COALESCE(SUM(tamanho_bytes), 0) FROM documentos"
            ).fetchone()[0]
            por_cat = {}
            for row in conn.execute(
                "SELECT categoria_codigo, COUNT(*) as qtd FROM documentos GROUP BY categoria_codigo"
            ).fetchall():
                por_cat[row["categoria_codigo"]] = row["qtd"]
            return int(total), int(bytes_totais), por_cat
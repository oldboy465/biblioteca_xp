# -*- coding: utf-8 -*-
"""
Interface Principal Windows XP Classic / Luna Azul.
Biblioteca XP - Método Consultoria
"""

import logging
import os
import queue
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

from src import config_metadados as cfg
from src.banco_dados import GerenciadorBanco
from src.classificador_autonomo import (
    calcular_sha256,
    classificar_documento,
    extrair_conteudo_arquivo,
    gerar_citacao_abnt,
    inferir_titulo_e_identificadores,
    organizar_arquivo_no_acervo,
)
from src.exportador_backup import (
    exportar_bibtex,
    exportar_planilha_xlsx,
    gerar_backup_integro,
)
from src.janelas_info import abrir_janela_diagnostico, abrir_janela_sobre


class AplicativoBibliotecaXP:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.pastas = cfg.garantir_estrutura_portatil()
        self._configurar_logger()
        self.db = GerenciadorBanco(self.pastas["data"] / "biblioteca_xp.db")

        self.fila_ui: queue.Queue = queue.Queue()
        self.cancelar_evento = threading.Event()
        self.processando = False
        self.doc_selecionado_id: Optional[int] = None

        self._configurar_janela_e_estilo()
        self._construir_interface()
        self._carregar_lista_documentos()
        self._atualizar_metricas_status()
        self.root.after(150, self._processar_fila_ui)

    def _configurar_logger(self) -> None:
        arq_log = self.pastas["logs"] / f"biblioteca_xp_{datetime.now().strftime('%Y%m%d')}.log"
        logging.basicConfig(
            filename=str(arq_log),
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            encoding="utf-8",
        )
        logging.info("Aplicativo iniciado em modo portátil: %s", self.pastas["raiz"])

    def _configurar_janela_e_estilo(self) -> None:
        self.root.title(f"{cfg.APP_NAME} v{cfg.VERSION} — {cfg.ORGANIZATION}")
        self.root.geometry("1160x720")
        self.root.minsize(980, 620)
        self.root.configure(bg=cfg.XP_BG)

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=cfg.XP_BG)
        style.configure("XP.TLabelframe", background=cfg.XP_PANEL, bordercolor=cfg.XP_BORDER)
        style.configure(
            "XP.TLabelframe.Label",
            background=cfg.XP_PANEL,
            foreground=cfg.XP_BLUE_DARK,
            font=cfg.FONT_UI_BOLD,
        )
        style.configure(
            "Treeview",
            background=cfg.XP_WHITE,
            fieldbackground=cfg.XP_WHITE,
            foreground=cfg.XP_TEXT,
            font=cfg.FONT_UI,
            rowheight=23,
        )
        style.configure(
            "Treeview.Heading",
            background=cfg.XP_BLUE_SOFT,
            foreground=cfg.XP_TEXT,
            font=cfg.FONT_UI_BOLD,
        )
        style.configure(
            "XP.Horizontal.TProgressbar",
            troughcolor=cfg.XP_WHITE,
            background=cfg.XP_GREEN,
            bordercolor=cfg.XP_BORDER,
        )

    def _construir_interface(self) -> None:
        # 1. Barra Superior Azul Windows XP Luna
        header = tk.Frame(self.root, bg=cfg.XP_BLUE_DARK, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"  {cfg.APP_NAME} — Catalogação Autônoma, Indexação FTS5 e Preservação de Acervo",
            bg=cfg.XP_BLUE_DARK,
            fg=cfg.XP_WHITE,
            font=cfg.FONT_TITLE,
            anchor="w",
        ).pack(side="left", padx=6)

        barra_topo_dir = tk.Frame(header, bg=cfg.XP_BLUE_DARK)
        barra_topo_dir.pack(side="right", padx=10)
        tk.Button(
            barra_topo_dir,
            text="Diagnóstico Técnico",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            relief="raised",
            command=self._abrir_diagnostico,
        ).pack(side="left", padx=4)
        tk.Button(
            barra_topo_dir,
            text="Sobre / Autoria",
            font=cfg.FONT_UI_BOLD,
            bg=cfg.XP_BLUE_SOFT,
            relief="raised",
            command=lambda: abrir_janela_sobre(self.root),
        ).pack(side="left")

        # 2. Barra de Ferramentas Operacional
        toolbar = tk.Frame(self.root, bg=cfg.XP_PANEL, bd=1, relief="groove", padx=8, pady=6)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        self.var_copiar = tk.BooleanVar(value=True)

        tk.Button(
            toolbar,
            text="Importar Arquivos (PDF/DOCX/EPUB)",
            font=cfg.FONT_UI_BOLD,
            bg=cfg.XP_BLUE_SOFT,
            relief="raised",
            command=self._selecionar_arquivos_importar,
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            toolbar,
            text="Varrer Pasta Inteira (Recursivo)",
            font=cfg.FONT_UI_BOLD,
            bg=cfg.XP_PANEL,
            relief="raised",
            command=self._selecionar_pasta_importar,
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            toolbar,
            text="Processar Entrada_Autonoma",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            relief="raised",
            command=self._varrer_pasta_entrada,
        ).pack(side="left", padx=(0, 8))

        tk.Checkbutton(
            toolbar,
            text="Preservar originais (Copiar em vez de Mover)",
            variable=self.var_copiar,
            bg=cfg.XP_PANEL,
            fg=cfg.XP_TEXT,
            font=cfg.FONT_UI,
        ).pack(side="left", padx=4)

        self.btn_cancelar = tk.Button(
            toolbar,
            text="Cancelar Lote",
            font=cfg.FONT_UI_BOLD,
            bg="#F8D7DA",
            fg=cfg.XP_WARN,
            state="disabled",
            command=self._solicitar_cancelamento,
        )
        self.btn_cancelar.pack(side="right", padx=(4, 0))

        tk.Button(
            toolbar,
            text="Backup Íntegro (SHA-256)",
            font=cfg.FONT_UI_BOLD,
            bg="#DFF0D8",
            fg=cfg.XP_TEXT,
            command=self._executar_backup,
        ).pack(side="right", padx=4)

        tk.Button(
            toolbar,
            text="Abrir Pasta Acervo",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            command=lambda: os.startfile(str(self.pastas["acervo"])),
        ).pack(side="right", padx=4)

        # 3. Barra de Pesquisa Full-Text e Filtro de Categoria
        filtro_bar = tk.LabelFrame(
            self.root,
            text=" Pesquisa Instantânea no Conteúdo (SQLite FTS5) & Filtro por Pasta Classificada ",
            bg=cfg.XP_PANEL,
            fg=cfg.XP_BLUE_DARK,
            font=cfg.FONT_UI_BOLD,
            padx=8,
            pady=6,
        )
        filtro_bar.pack(fill="x", padx=8, pady=4)

        tk.Label(filtro_bar, text="Termo / Conteúdo:", bg=cfg.XP_PANEL, font=cfg.FONT_UI).pack(side="left")
        self.var_busca = tk.StringVar()
        ent_busca = tk.Entry(
            filtro_bar,
            textvariable=self.var_busca,
            width=38,
            bg=cfg.XP_WHITE,
            fg=cfg.XP_TEXT,
            font=cfg.FONT_UI,
            relief="sunken",
            bd=2,
        )
        ent_busca.pack(side="left", padx=(4, 10))
        ent_busca.bind("<Return>", lambda e: self._carregar_lista_documentos())

        tk.Label(filtro_bar, text="Pasta / Categoria:", bg=cfg.XP_PANEL, font=cfg.FONT_UI).pack(side="left")
        opcoes_cat = ["TODOS — Todo o Acervo"] + [
            f"{cod} — {rot}" for cod, rot in cfg.ROTULOS_CATEGORIAS.items()
        ]
        self.combo_filtro_cat = ttk.Combobox(
            filtro_bar, values=opcoes_cat, state="readonly", width=36, font=cfg.FONT_UI
        )
        self.combo_filtro_cat.current(0)
        self.combo_filtro_cat.pack(side="left", padx=(4, 8))
        self.combo_filtro_cat.bind("<<ComboboxSelected>>", lambda e: self._carregar_lista_documentos())

        tk.Button(
            filtro_bar,
            text="Pesquisar",
            font=cfg.FONT_UI_BOLD,
            bg=cfg.XP_BLUE_SOFT,
            width=11,
            command=self._carregar_lista_documentos,
        ).pack(side="left", padx=2)

        tk.Button(
            filtro_bar,
            text="Limpar",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            width=8,
            command=self._limpar_filtros,
        ).pack(side="left", padx=2)

        tk.Button(
            filtro_bar,
            text="Exportar XLSX",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            command=self._exportar_xlsx_ui,
        ).pack(side="right", padx=2)

        tk.Button(
            filtro_bar,
            text="Exportar BibTeX",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            command=self._exportar_bib_ui,
        ).pack(side="right", padx=2)

        # 4. Área Central Dividida: Tabela de Acervo (Esquerda) + Fichamento & Detalhes (Direita)
        paned = tk.PanedWindow(
            self.root, orient="horizontal", bg=cfg.XP_BG, sashwidth=6, sashrelief="raised"
        )
        paned.pack(fill="both", expand=True, padx=8, pady=4)

        # Painel Esquerdo: Lista do Acervo
        esq = tk.LabelFrame(
            paned,
            text=" Acervo Catalogado e Organizado por Pastas ",
            bg=cfg.XP_PANEL,
            fg=cfg.XP_BLUE_DARK,
            font=cfg.FONT_UI_BOLD,
            padx=6,
            pady=6,
        )
        paned.add(esq, width=640)

        colunas = ("id", "categoria", "titulo", "paginas", "ano")
        self.tree = ttk.Treeview(esq, columns=colunas, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("categoria", text="Pasta / Classe")
        self.tree.heading("titulo", text="Título Identificado")
        self.tree.heading("paginas", text="Págs.")
        self.tree.heading("ano", text="Ano")

        self.tree.column("id", width=44, anchor="center")
        self.tree.column("categoria", width=155, anchor="w")
        self.tree.column("titulo", width=310, anchor="w")
        self.tree.column("paginas", width=52, anchor="center")
        self.tree.column("ano", width=52, anchor="center")

        scroll_y = ttk.Scrollbar(esq, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._ao_selecionar_documento)
        self.tree.bind("<Double-1>", lambda e: self._abrir_arquivo_selecionado())

        # Painel Direito: Metadados, Reclassificação e Fichamento
        dir_frame = tk.LabelFrame(
            paned,
            text=" Metadados, Citação ABNT & Fichamento da Obra ",
            bg=cfg.XP_PANEL,
            fg=cfg.XP_BLUE_DARK,
            font=cfg.FONT_UI_BOLD,
            padx=8,
            pady=6,
        )
        paned.add(dir_frame, width=480)

        self.var_titulo = tk.StringVar()
        self.var_autores = tk.StringVar()
        self.var_ano = tk.StringVar()
        self.var_ident = tk.StringVar()
        self.var_tags = tk.StringVar()
        self.var_caminho_info = tk.StringVar(value="Nenhum documento selecionado.")

        campos = [
            ("Título:", self.var_titulo),
            ("Autores:", self.var_autores),
            ("Ano:", self.var_ano),
            ("DOI / ISBN:", self.var_ident),
            ("Palavras-chave:", self.var_tags),
        ]
        for rotulo, var in campos:
            f = tk.Frame(dir_frame, bg=cfg.XP_PANEL)
            f.pack(fill="x", pady=2)
            tk.Label(f, text=rotulo, width=13, anchor="w", bg=cfg.XP_PANEL, font=cfg.FONT_UI_BOLD).pack(side="left")
            tk.Entry(
                f, textvariable=var, bg=cfg.XP_WHITE, fg=cfg.XP_TEXT, font=cfg.FONT_UI, relief="sunken", bd=2
            ).pack(side="left", fill="x", expand=True)

        f_cat = tk.Frame(dir_frame, bg=cfg.XP_PANEL)
        f_cat.pack(fill="x", pady=2)
        tk.Label(f_cat, text="Pasta Destino:", width=13, anchor="w", bg=cfg.XP_PANEL, font=cfg.FONT_UI_BOLD).pack(side="left")
        self.combo_doc_cat = ttk.Combobox(
            f_cat,
            values=list(cfg.CATEGORIAS_ACERVO.keys()),
            state="readonly",
            width=24,
            font=cfg.FONT_UI,
        )
        self.combo_doc_cat.pack(side="left")

        tk.Label(
            dir_frame,
            textvariable=self.var_caminho_info,
            bg=cfg.XP_BLUE_SOFT,
            fg=cfg.XP_TEXT,
            font=cfg.FONT_SUBTITLE,
            anchor="w",
            padx=6,
            pady=3,
        ).pack(fill="x", pady=(4, 4))

        tk.Label(dir_frame, text="Referência ABNT NBR 6023:", bg=cfg.XP_PANEL, font=cfg.FONT_UI_BOLD, anchor="w").pack(fill="x")
        self.txt_abnt = tk.Text(
            dir_frame, height=2, bg=cfg.XP_WHITE, fg=cfg.XP_TEXT, font=cfg.FONT_UI, relief="sunken", bd=2, wrap="word"
        )
        self.txt_abnt.pack(fill="x", pady=(1, 4))

        tk.Label(dir_frame, text="Fichamento / Notas de Leitura & Citações:", bg=cfg.XP_PANEL, font=cfg.FONT_UI_BOLD, anchor="w").pack(fill="x")
        self.txt_fichamento = tk.Text(
            dir_frame, height=8, bg=cfg.XP_WHITE, fg=cfg.XP_TEXT, font=cfg.FONT_UI, relief="sunken", bd=2, wrap="word"
        )
        self.txt_fichamento.pack(fill="both", expand=True, pady=(1, 6))

        btns_doc = tk.Frame(dir_frame, bg=cfg.XP_PANEL)
        btns_doc.pack(fill="x")
        tk.Button(
            btns_doc,
            text="Salvar Alterações",
            font=cfg.FONT_UI_BOLD,
            bg=cfg.XP_BLUE_SOFT,
            command=self._salvar_edicao_documento,
        ).pack(side="left", padx=(0, 4))
        tk.Button(
            btns_doc,
            text="Gerar ABNT",
            font=cfg.FONT_UI,
            bg=cfg.XP_PANEL,
            command=self._regerar_abnt_ui,
        ).pack(side="left", padx=4)
        tk.Button(
            btns_doc,
            text="Abrir Arquivo",
            font=cfg.FONT_UI_BOLD,
            bg="#DFF0D8",
            command=self._abrir_arquivo_selecionado,
        ).pack(side="right", padx=(4, 0))
        tk.Button(
            btns_doc,
            text="Remover Registro",
            font=cfg.FONT_UI,
            bg="#F8D7DA",
            fg=cfg.XP_WARN,
            command=self._remover_registro_ui,
        ).pack(side="right", padx=4)

        # 5. Painel Inferior de Log Técnico + Barra de Progresso + Barra de Status XP
        log_frame = tk.LabelFrame(
            self.root,
            text=" Console de Classificação Autônoma & Auditoria ",
            bg=cfg.XP_PANEL,
            fg=cfg.XP_BLUE_DARK,
            font=cfg.FONT_UI_BOLD,
            padx=6,
            pady=4,
        )
        log_frame.pack(fill="x", padx=8, pady=(2, 4))

        self.txt_log = tk.Text(
            log_frame, height=4, bg=cfg.XP_WHITE, fg=cfg.XP_TEXT, font=cfg.FONT_MONO, relief="sunken", bd=2
        )
        self.txt_log.pack(fill="x")
        self._registrar_log_ui("Sistema pronto. Nenhuma conexão externa necessária. Selecione arquivos ou pastas para organizar.")

        status_bar = tk.Frame(self.root, bg=cfg.XP_STATUS_BG, bd=1, relief="sunken", height=26)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)

        self.var_status = tk.StringVar(value="Pronto — Modo Offline Portátil")
        tk.Label(
            status_bar, textvariable=self.var_status, bg=cfg.XP_STATUS_BG, fg=cfg.XP_TEXT, font=cfg.FONT_UI, anchor="w"
        ).pack(side="left", padx=8)

        self.progresso = ttk.Progressbar(
            status_bar, style="XP.Horizontal.TProgressbar", length=220, mode="determinate"
        )
        self.progresso.pack(side="right", padx=8, pady=3)

        self.var_metricas = tk.StringVar(value="Acervo: 0 itens")
        tk.Label(
            status_bar, textvariable=self.var_metricas, bg=cfg.XP_STATUS_BG, fg=cfg.XP_BLUE_DARK, font=cfg.FONT_UI_BOLD
        ).pack(side="right", padx=12)

    def _registrar_log_ui(self, msg: str) -> None:
        hora = datetime.now().strftime("%H:%M:%S")
        self.txt_log.insert("end", f"[{hora}] {msg}\n")
        self.txt_log.see("end")
        logging.info(msg)

    def _processar_fila_ui(self) -> None:
        try:
            while True:
                tipo, payload = self.fila_ui.get_nowait()
                if tipo == "LOG":
                    self._registrar_log_ui(payload)
                elif tipo == "PROGRESSO":
                    atual, total, texto = payload
                    self.progresso["maximum"] = max(1, total)
                    self.progresso["value"] = atual
                    self.var_status.set(texto)
                elif tipo == "CONCLUIDO":
                    self.processando = False
                    self.btn_cancelar.config(state="disabled")
                    self.progresso["value"] = 0
                    self.var_status.set(payload)
                    self._carregar_lista_documentos()
                    self._atualizar_metricas_status()
        except queue.Empty:
            pass
        self.root.after(150, self._processar_fila_ui)

    def _selecionar_arquivos_importar(self) -> None:
        if self.processando:
            messagebox.showwarning("Em andamento", "Aguarde a conclusão do lote atual.")
            return
        arqs = filedialog.askopenfilenames(
            title="Selecionar Documentos para Classificação Autônoma",
            filetypes=[
                ("Documentos Suportados", "*.pdf *.docx *.epub *.txt *.md"),
                ("Arquivos PDF", "*.pdf"),
                ("Todos os Arquivos", "*.*"),
            ],
        )
        if arqs:
            self._iniciar_lote_importacao([Path(a) for a in arqs])

    def _selecionar_pasta_importar(self) -> None:
        if self.processando:
            messagebox.showwarning("Em andamento", "Aguarde a conclusão do lote atual.")
            return
        pasta = filedialog.askdirectory(title="Selecionar Pasta de Documentos para Varredura")
        if pasta:
            self._varrer_e_iniciar(Path(pasta))

    def _varrer_pasta_entrada(self) -> None:
        if self.processando:
            return
        self._varrer_e_iniciar(self.pastas["entrada"])

    def _varrer_e_iniciar(self, raiz: Path) -> None:
        arquivos = [
            p for p in raiz.rglob("*")
            if p.is_file() and p.suffix.lower() in cfg.EXTENSOES_SUPORTADAS
        ]
        if not arquivos:
            messagebox.showinfo(
                "Nenhum arquivo encontrado",
                f"Nenhum arquivo suportado ({', '.join(cfg.EXTENSOES_SUPORTADAS)}) encontrado em:\n{raiz}",
            )
            return
        self._iniciar_lote_importacao(arquivos)

    def _solicitar_cancelamento(self) -> None:
        if self.processando:
            self.cancelar_evento.set()
            self._registrar_log_ui("Cancelamento solicitado pelo usuário. Finalizando arquivo atual...")

    def _iniciar_lote_importacao(self, arquivos: List[Path]) -> None:
        self.processando = True
        self.cancelar_evento.clear()
        self.btn_cancelar.config(state="normal")
        copiar = self.var_copiar.get()

        def worker() -> None:
            importados = 0
            duplicados = 0
            erros = 0
            total = len(arquivos)
            self.fila_ui.put(("LOG", f"Iniciando ingestão autônoma de {total} arquivo(s)..."))

            for idx, arq in enumerate(arquivos, start=1):
                if self.cancelar_evento.is_set():
                    self.fila_ui.put(("LOG", "Processamento em lote interrompido pelo usuário."))
                    break

                self.fila_ui.put(("PROGRESSO", (idx, total, f"Analisando ({idx}/{total}): {arq.name}")))
                try:
                    sha = calcular_sha256(arq)
                    existente = self.db.buscar_por_sha256(sha)
                    if existente:
                        duplicados += 1
                        self.fila_ui.put((
                            "LOG",
                            f"[DUPLICADO IGNORADO] {arq.name} já catalogado como ID #{existente['id']} ({existente['categoria_pasta']}).",
                        ))
                        continue

                    extraido = extrair_conteudo_arquivo(arq)
                    texto = str(extraido["texto"])
                    paginas = int(extraido.get("paginas") or 0)  # type: ignore[arg-type]
                    titulo, ano, ident = inferir_titulo_e_identificadores(
                        arq, texto, str(extraido["titulo_meta"])
                    )
                    cat_cod, conf, motivo = classificar_documento(arq, texto, paginas, titulo)

                    _, rel_path = organizar_arquivo_no_acervo(
                        origem=arq,
                        raiz_acervo=self.pastas["acervo"],
                        categoria_codigo=cat_cod,
                        titulo=titulo,
                        sha256=sha,
                        copiar_em_vez_de_mover=copiar,
                    )

                    autores = str(extraido["autor_meta"])
                    cit_abnt = gerar_citacao_abnt(autores, titulo, ano, ident)

                    self.db.inserir_documento({
                        "sha256": sha,
                        "titulo": titulo,
                        "autores": autores,
                        "ano": ano,
                        "categoria_codigo": cat_cod,
                        "categoria_pasta": cfg.CATEGORIAS_ACERVO[cat_cod],
                        "nome_arquivo": Path(rel_path).name,
                        "caminho_relativo": rel_path,
                        "extensao": arq.suffix.lower(),
                        "paginas": paginas,
                        "tamanho_bytes": arq.stat().st_size,
                        "identificador_externo": ident,
                        "palavras_chave": str(extraido["palavras_meta"]),
                        "resumo": texto[:600].replace("\n", " "),
                        "fichamento": "",
                        "citacao_abnt": cit_abnt,
                        "confianca_classificacao": conf,
                        "motivo_classificacao": motivo,
                        "texto_extraido": texto[:150000],
                    })
                    importados += 1
                    self.fila_ui.put((
                        "LOG",
                        f"[OK -> {cfg.CATEGORIAS_ACERVO[cat_cod]}] {arq.name} ({paginas} págs., conf. {int(conf*100)}%)",
                    ))
                except Exception as exc:
                    erros += 1
                    self.fila_ui.put(("LOG", f"[ERRO] Falha ao processar {arq.name}: {exc}"))

            resumo_final = f"Lote finalizado: {importados} catalogados, {duplicados} duplicados ignorados, {erros} erros."
            self.fila_ui.put(("LOG", resumo_final))
            self.fila_ui.put(("CONCLUIDO", resumo_final))

        threading.Thread(target=worker, daemon=True).start()

    def _carregar_lista_documentos(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        sel_cat = self.combo_filtro_cat.get()
        cat_cod = "TODOS" if sel_cat.startswith("TODOS") else sel_cat.split(" — ")[0]
        docs = self.db.listar_documentos(termo_busca=self.var_busca.get(), categoria_codigo=cat_cod)

        for d in docs:
            self.tree.insert(
                "",
                "end",
                iid=str(d["id"]),
                values=(
                    d["id"],
                    d["categoria_pasta"],
                    d["titulo"],
                    d["paginas"],
                    d["ano"] or "-",
                ),
            )

    def _limpar_filtros(self) -> None:
        self.var_busca.set("")
        self.combo_filtro_cat.current(0)
        self._carregar_lista_documentos()

    def _ao_selecionar_documento(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        doc_id = int(sel[0])
        doc = self.db.obter_por_id(doc_id)
        if not doc:
            return

        self.doc_selecionado_id = doc_id
        self.var_titulo.set(doc["titulo"])
        self.var_autores.set(doc["autores"])
        self.var_ano.set(doc["ano"])
        self.var_ident.set(doc["identificador_externo"])
        self.var_tags.set(doc["palavras_chave"])
        self.combo_doc_cat.set(doc["categoria_codigo"])
        self.var_caminho_info.set(
            f"Arquivo: Data/Acervo/{doc['caminho_relativo']}  |  SHA256: {doc['sha256'][:16]}..."
        )

        self.txt_abnt.delete("1.0", "end")
        self.txt_abnt.insert("1.0", doc["citacao_abnt"])

        self.txt_fichamento.delete("1.0", "end")
        self.txt_fichamento.insert("1.0", doc["fichamento"])

    def _regerar_abnt_ui(self) -> None:
        cit = gerar_citacao_abnt(
            self.var_autores.get(),
            self.var_titulo.get(),
            self.var_ano.get(),
            self.var_ident.get(),
        )
        self.txt_abnt.delete("1.0", "end")
        self.txt_abnt.insert("1.0", cit)

    def _salvar_edicao_documento(self) -> None:
        if not self.doc_selecionado_id:
            messagebox.showinfo("Aviso", "Selecione um documento na lista primeiro.")
            return
        doc = self.db.obter_por_id(self.doc_selecionado_id)
        if not doc:
            return

        nova_cat = self.combo_doc_cat.get()
        nova_pasta = cfg.CATEGORIAS_ACERVO[nova_cat]
        caminho_atual = self.pastas["acervo"] / doc["caminho_relativo"]
        novo_rel = doc["caminho_relativo"]

        # Move fisicamente o arquivo caso o usuário altere a pasta de classificação
        if nova_cat != doc["categoria_codigo"] and caminho_atual.exists():
            dest_dir = self.pastas["acervo"] / nova_pasta
            dest_dir.mkdir(parents=True, exist_ok=True)
            novo_dest = dest_dir / caminho_atual.name
            if not novo_dest.exists():
                caminho_atual.replace(novo_dest)
            novo_rel = f"{nova_pasta}/{caminho_atual.name}"
            self._registrar_log_ui(f"Documento #{doc['id']} movido para {nova_pasta}.")

        self.db.atualizar_metadados_fichamento(
            doc_id=doc["id"],
            titulo=self.var_titulo.get().strip() or doc["titulo"],
            autores=self.var_autores.get().strip(),
            ano=self.var_ano.get().strip(),
            categoria_codigo=nova_cat,
            categoria_pasta=nova_pasta,
            caminho_relativo=novo_rel,
            nome_arquivo=Path(novo_rel).name,
            identificador_externo=self.var_ident.get().strip(),
            palavras_chave=self.var_tags.get().strip(),
            resumo=doc["resumo"],
            fichamento=self.txt_fichamento.get("1.0", "end").strip(),
            citacao_abnt=self.txt_abnt.get("1.0", "end").strip(),
        )
        self._carregar_lista_documentos()
        self._registrar_log_ui(f"Metadados e fichamento do documento #{doc['id']} salvos.")

    def _abrir_arquivo_selecionado(self) -> None:
        if not self.doc_selecionado_id:
            return
        doc = self.db.obter_por_id(self.doc_selecionado_id)
        if not doc:
            return
        caminho = self.pastas["acervo"] / doc["caminho_relativo"]
        if caminho.exists():
            os.startfile(str(caminho))
        else:
            messagebox.showerror("Arquivo não encontrado", f"Caminho ausente:\n{caminho}")

    def _remover_registro_ui(self) -> None:
        if not self.doc_selecionado_id:
            return
        if messagebox.askyesno(
            "Confirmar Remoção",
            "Deseja remover este registro do catálogo SQLite?\n(O arquivo físico em Data/Acervo será preservado por segurança.)",
        ):
            self.db.excluir_documento(self.doc_selecionado_id)
            self.doc_selecionado_id = None
            self._carregar_lista_documentos()
            self._atualizar_metricas_status()

    def _exportar_xlsx_ui(self) -> None:
        docs = self.db.listar_documentos(limite=50000)
        if not docs:
            messagebox.showinfo("Acervo vazio", "Não há documentos catalogados para exportar.")
            return
        dest = self.pastas["exports"] / f"Catalogo_BibliotecaXP_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        try:
            exportar_planilha_xlsx(docs, dest)
            self._registrar_log_ui(f"Planilha Excel exportada: {dest}")
            messagebox.showinfo("Exportação Concluída", f"Planilha salva em:\n{dest}")
        except Exception as exc:
            messagebox.showerror("Erro na Exportação", str(exc))

    def _exportar_bib_ui(self) -> None:
        docs = self.db.listar_documentos(limite=50000)
        if not docs:
            messagebox.showinfo("Acervo vazio", "Não há documentos catalogados para exportar.")
            return
        dest = self.pastas["exports"] / f"Referencias_BibliotecaXP_{datetime.now().strftime('%Y%m%d_%H%M%S')}.bib"
        exportar_bibtex(docs, dest)
        self._registrar_log_ui(f"Arquivo BibTeX exportado: {dest}")
        messagebox.showinfo("Exportação Concluída", f"Arquivo BibTeX salvo em:\n{dest}")

    def _executar_backup(self) -> None:
        try:
            pasta_bkp = gerar_backup_integro(
                self.pastas["data"] / "biblioteca_xp.db",
                self.pastas["acervo"],
                self.pastas["backups"],
            )
            self._registrar_log_ui(f"Backup íntegro com SHA256SUMS concluído em: {pasta_bkp}")
            messagebox.showinfo(
                "Backup Concluído",
                f"Snapshot do banco SQLite e manifesto SHA256SUMS.txt gerados com sucesso em:\n{pasta_bkp}",
            )
        except Exception as exc:
            messagebox.showerror("Erro no Backup", str(exc))

    def _atualizar_metricas_status(self) -> None:
        total, bytes_tot, _ = self.db.estatisticas_acervo()
        mb = bytes_tot / (1024 * 1024)
        self.var_metricas.set(f"Acervo: {total} obras ({mb:.1f} MB)")

    def _abrir_diagnostico(self) -> None:
        total, _, _ = self.db.estatisticas_acervo()
        abrir_janela_diagnostico(self.root, self.pastas, total)
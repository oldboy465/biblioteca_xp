<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0054E3,50:3D95FF,100:0054E3&height=125&section=header&text=BIBLIOTECA%20XP&fontSize=42&fontColor=FFFFFF&fontAlignY=45&desc=SU%C3%8DTE%20XP%20CLASSIC%20%E2%80%A2%20CATALOGA%C3%87%C3%83O%20AUT%C3%94NOMA%20%26%20PRESERVA%C3%87%C3%83O%20OFFLINE&descSize=13&descAlignY=76" width="100%" alt="Biblioteca XP Banner"/>

[![Versão](https://img.shields.io/badge/VERS%C3%83O-1.0.0.2026-0054E3?style=for-the-badge&logo=windows&logoColor=white)]([https://github.com/oldboy465/biblioteca_xp](https://github.com/oldboy465/biblioteca_xp)) [![Python](https://img.shields.io/badge/PYTHON-3.12%2B-2E8B57?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/) [![Banco](https://img.shields.io/badge/SQLITE-FTS5%20BM25-3D95FF?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/fts5.html) [![Offline](https://img.shields.io/badge/MODO-100%25%20OFFLINE%20%26%20PORT%C3%81TIL-0054E3?style=for-the-badge)](#arquitetura-e-engenharia-do-sistema) [![Integridade](https://img.shields.io/badge/INTEGRIDADE-SHA--256%20%2B%20SBOM-2E8B57?style=for-the-badge)](#integridade-auditoria-e-preservação) [![Organização](https://img.shields.io/badge/M%C3%89TODO%20CONSULTORIA-ENGENHARIA%20%26%20DADOS-1B365D?style=for-the-badge)](https://portal.mconsult.ia.br/)

<p align="center">
  <strong>Sistema Desktop Profissional de Ingestão Documental, Classificação Heurística Autônoma, Indexação Full-Text (FTS5), Fichamento Acadêmico ABNT NBR 6023 e Preservação Criptográfica de Acervos.</strong>
</p>

[Visão Geral](#visão-geral-e-soberania-digital) • [Arquitetura](#arquitetura-e-engenharia-do-sistema) • [Motor Autônomo](#motor-de-classificação-heurística-autônoma) • [SQLite FTS5](#persistência-sqlite-wal-e-indexação-fts5) • [Identidade XP](#identidade-visual-windows-xp-classic--luna-azul) • [Compilação & Build](#compilação-pe-metadata-e-distribuição-portátil) • [Autoria](#autoria-e-propriedade-intelectual)

</div>

---

## Visão Geral e Soberania Digital

O **Biblioteca XP** (`biblioteca_xp.exe`) é um utilitário desktop nativo para Windows 10 e Windows 11 pertencente à **Suíte XP Classic**, desenvolvido pela **Método Consultoria** para resolver a dispersão, duplicação e vulnerabilidade de acervos digitais extensos — reunindo artigos científicos, livros, datasheets de microcontroladores (como ESP32), normas técnicas, atos administrativos e recortes de estudo em um único ambiente autônomo.

> [!IMPORTANT]
> **Princípio Fundamental de Autonomia Digital:** Este software pertence integralmente ao usuário. Opera **100% offline**, sem telemetria oculta, sem contas em nuvem, sem APIs pagas, sem dependência de navegador e sem gravação obrigatória no Registro do Windows. Todo o acervo físico e seu banco relacional podem ser armazenados, transportados em pendrive ou HD externo, restaurados e recompilados por décadas.

| Pilar Técnico | Implementação no Biblioteca XP | Benefício Direto |
| :--- | :--- | :--- |
| **Autonomia Offline** | Extração nativa via PyMuPDF (`fitz`), `python-docx` e parser XML/ZIP para EPUB. | Zero dependência de internet ou servidores externos. |
| **Deduplicação SHA-256** | Cálculo de digest criptográfico em blocos de 64 KB antes da catalogação. | Impede arquivos repetidos mesmo com nomes diferentes. |
| **Taxonomia Autônoma** | Motor heurístico multi-domínio (léxico, regex técnico/acadêmico e paginação). | Distribui arquivos automaticamente em 6 pastas estruturadas. |
| **Busca Full-Text BM25** | Índice invertido **SQLite FTS5** sincronizado via triggers SQL automáticos. | Pesquisa instantânea dentro do texto completo de centenas de PDFs. |
| **Preservação Blindada** | Snapshots versionados do `.db` acompanhados de manifesto `SHA256SUMS.txt`. | Auditoria matemática contra perda ou corrupção silenciosa de dados. |

## Arquitetura e Engenharia do Sistema

A aplicação segue uma **arquitetura modular desacoplada** em Python 3.12+, separando interface gráfica (Tkinter/ttk), regras de classificação heurística, persistência transacional SQLite WAL, rotinas de backup criptográfico e geração de artefatos de compilação Windows.

```mermaid
flowchart LR
    subgraph INGESTAO["1. Ingestão & Auditoria"]
        A[Arquivos / Pastas / Entrada_Autonoma] --> B[Hash SHA-256<br/>Blocos 64 KB]
        B --> C{Duplicata no<br/>SQLite?}
        C -- Sim --> D[Ignora e Registra<br/>Log Técnico]
        C -- Não --> E[Extrator Offline<br/>PDF / DOCX / EPUB / TXT / MD]
    end

    subgraph MOTOR["2. Inteligência Heurística"]
        E --> F[Inferência de Título,<br/>Ano, DOI e ISBN]
        F --> G[Classificador Multi-Domínio<br/>6 Categorias Estruturais]
    end

    subgraph PERSISTENCIA["3. Persistência & Busca"]
        G --> H[Organizador Físico<br/>Data/Acervo/Classe/]
        G --> I[(SQLite 3 + FTS5<br/>biblioteca_xp.db)]
        I --> J[Triggers FTS5<br/>Ranking BM25]
    end

    subgraph SAIDA["4. Produtividade & Backup"]
        J --> K[Interface XP Classic<br/>Fichamento & ABNT NBR 6023]
        K --> L[Exportação .XLSX / .BIB]
        H & I --> M[Backup Íntegro<br/>Snapshot + SHA256SUMS.txt]
    end

    style INGESTAO fill:#F5F4EA,stroke:#7F9DB9,stroke-width:2px
    style MOTOR fill:#D6DFF7,stroke:#0054E3,stroke-width:2px
    style PERSISTENCIA fill:#F5F4EA,stroke:#2E8B57,stroke-width:2px
    style SAIDA fill:#E3DFCE,stroke:#7F9DB9,stroke-width:2px
```

### Estrutura de Diretórios do Projeto e Ambiente Portátil

```text
biblioteca-xp/
├── main.py                          # Ponto de entrada com DPI Awareness (Win32 shcore)
├── gerar_artefatos_build.py         # Gerador de PE Version Info, Manifesto, SBOM e Docs
├── gerarreadme.py                   # Gerador automatizado desta documentação técnica
├── build_exe.bat                    # Pipeline automatizado PyInstaller + SHA-256
├── preparar_projeto.bat             # Inicializador de árvore de diretórios portáteis
├── version_info.txt                 # Metadados PE nativos (Locale 1046 - Português Brasil)
├── app.manifest                     # Manifesto Win32 (asInvoker, Win10/11, DPI Aware)
├── requirements.txt                 # Dependências com versões fixadas
├── LICENSE.txt                      # Licença de propriedade intelectual e autonomia de dados
├── CHANGELOG.txt                    # Histórico técnico de versões
├── BUILD_INFO.txt                   # Metadados da compilação
├── Documentation/
│   └── sbom_cyclonedx.json          # Software Bill of Materials (CycloneDX v1.5)
├── src/
│   ├── __init__.py                  # Inicialização do pacote
│   ├── config_metadados.py          # Paleta Luna Azul, constantes e resolução portátil
│   ├── banco_dados.py               # Camada SQLite WAL, FTS5, triggers e estatísticas
│   ├── classificador_autonomo.py    # Extratores offline, regex heurístico e ABNT
│   ├── exportador_backup.py         # Geradores XLSX, BibTeX e Backup Íntegro SHA-256
│   ├── interface_xp.py              # GUI principal, worker threads e fila assíncrona
│   └── janelas_info.py              # Modais Sobre/Autoria e Diagnóstico Técnico
└── Data/                            # Criado localmente em tempo de execução (ignorado no Git)
    ├── biblioteca_xp.db             # Banco relacional SQLite + índice FTS5
    ├── Entrada_Autonoma/            # Caixa de entrada para ingestão em lote
    └── Acervo/                      # Organização física autônoma por classe
```

## Motor de Classificação Heurística Autônoma

Durante a importação de arquivos individuais, varredura recursiva de diretórios ou processamento de `Data/Entrada_Autonoma/`, o motor extrai metadados nativos, contagem de páginas e até 45 páginas estratégicas (40 iniciais + 5 finais) para calcular a pontuação de aderência por domínio:

$$\text{Score}(c) = \sum_{p \in P_c} \min\big(\text{ocorrências}(p, \text{corpus}),\, 4\big) + \Delta_{\text{estrutural}}(\text{páginas})$$

| Código Interno | Pasta Física em `Data/Acervo/` | Critérios Heurísticos de Classificação |
| :--- | :--- | :--- |
| `ARTIGOS` | `Artigos_Cientificos/` | Presença de *Abstract*, *Resumo*, *DOI*, *ISSN*, *Metodologia*, *Referências*, tipicamente entre 6 e 35 páginas. |
| `LIVROS` | `Livros_e_Manuais_Longos/` | Obras extensas (>= 45 páginas), presença de *ISBN*, *Sumário*, *Capítulo*, *Editora*, dissertações e teses. |
| `MANUAIS_TECNICOS` | `Manuais_Tecnicos_e_Datasheets/` | Vocabulário técnico/engenharia (*Datasheet*, *ESP32*, *Pinout*, *GPIO*, *UART*, *I2C*, *SPI*, *ISO/NBR*, *Python*, *SQL*). |
| `DOCUMENTOS` | `Documentos_Institucionais_e_Oficios/` | Atos normativos e administrativos (*Portaria*, *Resolução*, *Edital*, *Ofício*, *Processo nº*, *Contrato*, *Nota Orçamentária*). |
| `RECORTES` | `Recortes_e_Notas_Rapidas/` | Materiais curtos (1 a 5 páginas) sem estrutura formal de artigo científico ou ato administrativo. |
| `NAO_IDENTIFICADOS` | `Nao_Identificados_OCR_Pendente/` | PDFs com menos de 80 caracteres extraíveis (documentos digitalizados/imagem aguardando OCR). |

> [!TIP]
> **Prevenção Contra Sobrescrita:** Cada arquivo armazenado recebe como sufixo os 8 primeiros dígitos hexadecimais do seu hash SHA-256 (`Titulo_Sanitizado_a1b2c3d4.pdf`). Arquivos homônimos de conteúdos distintos coexistirão sem jamais sobrescrever o anterior.

## Persistência SQLite WAL e Indexação FTS5

O banco local `Data/biblioteca_xp.db` opera em modo **WAL (`Write-Ahead Logging`)** com chaves estrangeiras ativas. A tabela virtual `documentos_fts` espelha automaticamente os campos textuais por meio de gatilhos SQL (`trg_doc_ai`, `trg_doc_ad`, `trg_doc_au`), permitindo buscas ranqueadas por relevância estatística **BM25**.

<details>
<summary><strong>Expandir DDL completo do esquema relacional SQLite + FTS5</strong></summary>

```sql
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

CREATE VIRTUAL TABLE IF NOT EXISTS documentos_fts USING fts5(
    titulo, autores, palavras_chave, resumo, fichamento, texto_extraido,
    content='documentos', content_rowid='id'
);
```

</details>

## Identidade Visual: Windows XP Classic / Luna Azul

A interface gráfica segue rigorosamente a paleta clássica **Windows XP Luna Azul**, combinando tipografia `Tahoma` para controles e `Consolas` para logs técnicos de auditoria, sem dependências web ou sobrecarga gráfica.

| Token | Código Hex | Aplicação na Interface |
| :--- | :--- | :--- |
| `XP_BG` | `#ECE9D8` | Fundo principal da janela e contêineres externos. |
| `XP_PANEL` | `#F5F4EA` | Painéis internos (`LabelFrame` / GroupBox) e barras de ferramentas. |
| `XP_BLUE_DARK` | `#0054E3` | Barra de título superior e cabeçalhos de seção. |
| `XP_BLUE_LIGHT` | `#3D95FF` | Destaques secundários e acentos visuais. |
| `XP_BLUE_SOFT` | `#D6DFF7` | Cabeçalhos de tabelas (`Treeview`) e faixas de metadados. |
| `XP_BORDER` | `#7F9DB9` | Delimitadores estruturais e bordas de campos. |
| `XP_GREEN` | `#2E8B57` | Indicador clássico de progresso de processamento em lote. |
| `XP_STATUS_BG` | `#E3DFCE` | Barra inferior de status e métricas do acervo. |

## Compilação, PE Metadata e Distribuição Portátil

### 1. Execução via Código-Fonte
```bat
pip install -r requirements.txt
python main.py
```

### 2. Geração de Artefatos Oficiais e Compilação `.exe`
```bat
python gerar_artefatos_build.py
build_exe.bat
```

O pipeline `build_exe.bat` executa:
1. Validação do Python 3.12+ e instalação determinística das dependências (`requirements.txt`).
2. Limpeza controlada de artefatos temporários (`build/`, `dist/`, `*.spec`).
3. Empacotamento via PyInstaller (`--onefile --windowed --clean`) embutindo `version_info.txt` (Locale `1046` pt-BR) e `app.manifest` (`asInvoker`).
4. Geração do arquivo `dist/SHA256SUMS.txt` com os digests SHA-256 dos binários distribuídos.

> [!CAUTION]
> **Segurança e Privacidade do Acervo:** As pastas `Data/`, `Backups/`, `Exports/`, `Logs/` e `Config/` são criadas localmente em modo portátil e bloqueadas no `.gitignore`. Nunca versione seu banco `biblioteca_xp.db` ou seus documentos privados em repositórios públicos.

## Integridade, Auditoria e Preservação

* **Backup Íntegro em 1 Clique:** Cria em `Backups/Backup_BibliotecaXP_AAAAMMDD_HHMMSS/` uma cópia consistente do banco `biblioteca_xp.db`, relatório resumo e o manifesto `SHA256SUMS.txt` de todos os arquivos físicos do acervo.
* **SBOM CycloneDX v1.5:** Inventário formal das bibliotecas de terceiros (`PyMuPDF`, `openpyxl`, `python-docx`) e respectivas licenças em `Documentation/sbom_cyclonedx.json`.
* **Exportação Interoperável:** Exportação completa de catálogo, citações **ABNT NBR 6023** e fichamentos para **Excel (`.xlsx`)** e **BibTeX (`.bib`)**.

---

## Autoria e Propriedade Intelectual

| Atributo | Especificação Oficial |
| :--- | :--- |
| **Desenvolvedor** | **Philipe Sampaio Lima** |
| **Formação Acadêmica** | Bacharel em Administração • Especialista em Estatística • Mestre em Engenharia de Computação e Sistemas (UEMA) |
| **Organização** | **Método Consultoria — Engenharia de Software, Dados & Estatística** |
| **Localidade** | São Luís, Maranhão, Brasil |
| **Site Institucional** | [https://portal.mconsult.ia.br/](https://portal.mconsult.ia.br/) |
| **GitHub** | [https://github.com/oldboy465](https://github.com/oldboy465) |
| **Contato Direto** | `ph465drive@gmail.com` • WhatsApp: `+55 (98) 98250-6920` |
| **Redes Profissionais** | Instagram: `@cienciaegestaoph` • `@philipe.sl` |
| **Copyright** | `Copyright © 2026 Philipe Sampaio Lima. Todos os direitos reservados.` |

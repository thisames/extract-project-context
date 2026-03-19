import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


# ══════════════════════════════════════════════════════════════
#  LÓGICA DE EXTRAÇÃO
# ══════════════════════════════════════════════════════════════

# Mapeamento de extensão -> linguagem para blocos Markdown
EXTENSAO_LINGUAGEM = {
    '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
    '.jsx': 'jsx', '.tsx': 'tsx', '.java': 'java', '.kt': 'kotlin',
    '.go': 'go', '.rs': 'rust', '.rb': 'ruby', '.php': 'php',
    '.c': 'c', '.cpp': 'cpp', '.h': 'c', '.hpp': 'cpp',
    '.cs': 'csharp', '.swift': 'swift', '.dart': 'dart',
    '.html': 'html', '.css': 'css', '.scss': 'scss', '.less': 'less',
    '.json': 'json', '.xml': 'xml', '.yaml': 'yaml', '.yml': 'yaml',
    '.toml': 'toml', '.ini': 'ini', '.cfg': 'ini',
    '.sh': 'bash', '.bash': 'bash', '.zsh': 'zsh', '.fish': 'fish',
    '.sql': 'sql', '.md': 'markdown', '.r': 'r',
    '.vue': 'vue', '.svelte': 'svelte',
    '.dockerfile': 'dockerfile', '.tf': 'hcl',
    '.lua': 'lua', '.perl': 'perl', '.pl': 'perl',
    '.gradle': 'groovy', '.groovy': 'groovy',
}


def gerar_arvore_texto(arquivos_selecionados, caminho_base):
    """Gera uma representação textual da árvore de diretórios dos arquivos selecionados."""
    # Coletar caminhos relativos e montar árvore
    caminhos = sorted(os.path.relpath(f, caminho_base) for f in arquivos_selecionados)

    if not caminhos:
        return ""

    # Montar estrutura de diretórios
    tree_dict = {}
    for caminho in caminhos:
        parts = caminho.split(os.sep)
        current = tree_dict
        for part in parts:
            if part not in current:
                current[part] = {}
            current = current[part]

    lines = []

    def render(node, prefix=""):
        items = sorted(node.items(), key=lambda x: (len(x[1]) == 0, x[0].lower()))
        for i, (name, children) in enumerate(items):
            is_last = i == len(items) - 1
            connector = "└── " if is_last else "├── "
            lines.append(f"{prefix}{connector}{name}")
            if children:
                extension = "    " if is_last else "│   "
                render(children, prefix + extension)

    render(tree_dict)
    return "\n".join(lines)


def extrair_arquivos(arquivos_selecionados, caminho_base,
                     callback_progresso=None, formato='txt', incluir_arvore=True):
    """
    Recebe uma lista de caminhos absolutos, retorna o conteúdo extraído como string.
    formato: 'txt' ou 'md'
    """
    total = len(arquivos_selecionados)
    is_md = formato == 'md'
    partes = []

    # Cabeçalho
    nome_projeto = os.path.basename(caminho_base)
    if is_md:
        partes.append(f"# 📦 Contexto do Projeto: {nome_projeto}\n\n")
        partes.append(f"> Extraído de `{caminho_base}`\n")
        partes.append(f"> Total de arquivos: {total}\n\n")
    else:
        partes.append(f"PROJETO: {nome_projeto}\n")
        partes.append(f"CAMINHO: {caminho_base}\n")
        partes.append(f"TOTAL DE ARQUIVOS: {total}\n\n")

    # Árvore do projeto
    if incluir_arvore:
        arvore = gerar_arvore_texto(arquivos_selecionados, caminho_base)
        if is_md:
            partes.append("## 🗂️ Estrutura do Projeto\n\n")
            partes.append("```\n")
            partes.append(arvore)
            partes.append("\n```\n\n")
            partes.append("---\n\n")
        else:
            partes.append(f"{'=' * 60}\n")
            partes.append("ESTRUTURA DO PROJETO\n")
            partes.append(f"{'=' * 60}\n\n")
            partes.append(arvore)
            partes.append(f"\n\n{'=' * 60}\n\n")

    # Arquivos
    for i, caminho in enumerate(arquivos_selecionados, 1):
        caminho_relativo = os.path.relpath(caminho, caminho_base)

        if callback_progresso:
            callback_progresso(i, total, caminho_relativo)

        try:
            with open(caminho, 'r', encoding='utf-8') as f:
                conteudo = f.read()

            if is_md:
                ext = os.path.splitext(caminho)[1].lower()
                lang = EXTENSAO_LINGUAGEM.get(ext, '')
                partes.append(f"## 📄 `{caminho_relativo}`\n\n")
                partes.append(f"```{lang}\n")
                partes.append(conteudo)
                if not conteudo.endswith('\n'):
                    partes.append('\n')
                partes.append("```\n\n")
            else:
                partes.append(f"\n{'=' * 60}\n")
                partes.append(f"ARQUIVO: {caminho_relativo}\n")
                partes.append(f"{'=' * 60}\n\n")
                partes.append(conteudo)
                partes.append("\n")

        except UnicodeDecodeError:
            if is_md:
                partes.append(f"## 📄 `{caminho_relativo}` ⚠️ BINÁRIO IGNORADO\n\n")
            else:
                partes.append(f"\n{'=' * 60}\n")
                partes.append(f"ARQUIVO: {caminho_relativo} [BINÁRIO IGNORADO]\n")
                partes.append(f"{'=' * 60}\n\n")
        except Exception as e:
            partes.append(f"\n[ERRO AO LER {caminho_relativo}]: {e}\n")

    return "".join(partes)


# ══════════════════════════════════════════════════════════════
#  CONSTANTES PADRÃO
# ══════════════════════════════════════════════════════════════

DIRS_IGNORADOS_PADRAO = [
    '.git', '.vscode', '.idea', '__pycache__', 'node_modules',
    '.venv', 'env', 'venv', 'build', 'dist', '.next', '.nuxt',
    '.cache', '.pytest_cache', '.mypy_cache', 'coverage',
]

EXTENSOES_IGNORADAS_PADRAO = [
    '.pyc', '.pyo', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.webp',
    '.exe', '.dll', '.so', '.dylib', '.pdf', '.zip', '.tar', '.gz', '.rar',
    '.mp4', '.mp3', '.wav', '.avi', '.mov',
    '.sqlite3', '.db', '.lock', '.map',
    '.woff', '.woff2', '.ttf', '.eot',
]

CHECK = "☑"
UNCHECK = "☐"


# ══════════════════════════════════════════════════════════════
#  APLICAÇÃO GUI
# ══════════════════════════════════════════════════════════════

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("📦 Extrator de Contexto de Projeto")
        self.geometry("1100x750")
        self.minsize(900, 600)

        # Estado
        self.caminho_projeto = tk.StringVar()
        self.checked: dict[str, bool] = {}   # item_id -> True/False
        self.item_path: dict[str, str] = {}  # item_id -> caminho absoluto
        self.item_is_dir: dict[str, bool] = {}
        self.formato_saida = tk.StringVar(value='md')
        self.incluir_arvore = tk.BooleanVar(value=True)

        self._build_ui()

    # ── Construção da interface ──────────────────────────────

    def _build_ui(self):
        # --- Barra superior ---
        top = ttk.Frame(self, padding=8)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Pasta do projeto:").pack(side=tk.LEFT)
        entry = ttk.Entry(top, textvariable=self.caminho_projeto, width=50)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 6))
        entry.bind("<Return>", lambda e: self._carregar_path_colado())
        ttk.Button(top, text="▶ Carregar", command=self._carregar_path_colado).pack(side=tk.LEFT)
        ttk.Button(top, text="📂 Escolher pasta…", command=self._escolher_pasta).pack(side=tk.LEFT, padx=(4, 0))
        ttk.Button(top, text="🔄 Recarregar", command=self._recarregar).pack(side=tk.LEFT, padx=(4, 0))

        # --- Corpo principal (PanedWindow com 3 painéis) ---
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 4))

        # ━━━ PAINEL ESQUERDO: árvore ━━━
        left_frame = ttk.LabelFrame(paned, text="Arquivos do projeto", padding=4)
        paned.add(left_frame, weight=3)

        # Toolbar da árvore
        tree_toolbar = ttk.Frame(left_frame)
        tree_toolbar.pack(fill=tk.X, pady=(0, 4))
        ttk.Button(tree_toolbar, text="✅ Tudo", command=self._marcar_tudo).pack(side=tk.LEFT, padx=2)
        ttk.Button(tree_toolbar, text="❌ Nada", command=self._desmarcar_tudo).pack(side=tk.LEFT, padx=2)
        ttk.Button(tree_toolbar, text="🔄 Inverter", command=self._inverter_selecao).pack(side=tk.LEFT, padx=2)

        self.contagem_label = ttk.Label(tree_toolbar, text="0 selecionado(s)")
        self.contagem_label.pack(side=tk.RIGHT, padx=4)

        # Campo de busca
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(search_frame, text="🔍").pack(side=tk.LEFT)
        self.busca_var = tk.StringVar()
        self.busca_var.trace_add('write', self._on_busca_changed)
        busca_entry = ttk.Entry(search_frame, textvariable=self.busca_var)
        busca_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

        # Árvore de arquivos
        tree_container = ttk.Frame(left_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_container, columns=("check",), show="tree", selectmode="browse")
        self.tree.column("#0", width=400, stretch=True)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<Button-1>", self._on_tree_click)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # ━━━ PAINEL CENTRAL: resultado / preview ━━━
        center_frame = ttk.LabelFrame(paned, text="Resultado da extração", padding=4)
        paned.add(center_frame, weight=3)

        # Toolbar do resultado
        result_toolbar = ttk.Frame(center_frame)
        result_toolbar.pack(fill=tk.X, pady=(0, 4))

        self.result_label = ttk.Label(result_toolbar, text="Clique em um arquivo para preview ou extraia para ver o resultado aqui.")
        self.result_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_copiar = ttk.Button(result_toolbar, text="📋 Copiar tudo", command=self._copiar_resultado)
        self.btn_copiar.pack(side=tk.RIGHT, padx=(4, 0))
        self.btn_copiar.config(state=tk.DISABLED)

        self.btn_salvar = ttk.Button(result_toolbar, text="💾 Salvar", command=self._salvar_resultado)
        self.btn_salvar.pack(side=tk.RIGHT, padx=(4, 0))
        self.btn_salvar.config(state=tk.DISABLED)

        # Área de texto do resultado
        result_container = ttk.Frame(center_frame)
        result_container.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(result_container, wrap=tk.NONE, state=tk.DISABLED,
                                    font=("Menlo", 11), bg="#1e1e1e", fg="#d4d4d4",
                                    insertbackground="#d4d4d4", selectbackground="#264f78",
                                    padx=8, pady=8)
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        result_scroll_y = ttk.Scrollbar(result_container, orient=tk.VERTICAL, command=self.result_text.yview)
        result_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.configure(yscrollcommand=result_scroll_y.set)

        result_scroll_x = ttk.Scrollbar(center_frame, orient=tk.HORIZONTAL, command=self.result_text.xview)
        result_scroll_x.pack(fill=tk.X)
        self.result_text.configure(xscrollcommand=result_scroll_x.set)

        # Guarda o conteúdo extraído para copiar/salvar
        self.resultado_conteudo = ""

        # ━━━ PAINEL DIREITO: configurações ━━━
        right_frame = ttk.Frame(paned, padding=4)
        paned.add(right_frame, weight=1)

        # Diretórios ignorados
        dir_frame = ttk.LabelFrame(right_frame, text="📁 Pastas ignoradas", padding=4)
        dir_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        self.dirs_listbox = tk.Listbox(dir_frame, height=6, font=("Menlo", 10))
        self.dirs_listbox.pack(fill=tk.BOTH, expand=True)
        for d in DIRS_IGNORADOS_PADRAO:
            self.dirs_listbox.insert(tk.END, d)

        dir_btn_frame = ttk.Frame(dir_frame)
        dir_btn_frame.pack(fill=tk.X, pady=(4, 0))
        self.dir_entry = ttk.Entry(dir_btn_frame)
        self.dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        ttk.Button(dir_btn_frame, text="+", width=3, command=self._add_dir).pack(side=tk.LEFT)
        ttk.Button(dir_btn_frame, text="−", width=3, command=self._remove_dir).pack(side=tk.LEFT, padx=(2, 0))

        # Extensões ignoradas
        ext_frame = ttk.LabelFrame(right_frame, text="🚫 Extensões ignoradas", padding=4)
        ext_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        self.ext_listbox = tk.Listbox(ext_frame, height=6, font=("Menlo", 10))
        self.ext_listbox.pack(fill=tk.BOTH, expand=True)
        for e in EXTENSOES_IGNORADAS_PADRAO:
            self.ext_listbox.insert(tk.END, e)

        ext_btn_frame = ttk.Frame(ext_frame)
        ext_btn_frame.pack(fill=tk.X, pady=(4, 0))
        self.ext_entry = ttk.Entry(ext_btn_frame)
        self.ext_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        ttk.Button(ext_btn_frame, text="+", width=3, command=self._add_ext).pack(side=tk.LEFT)
        ttk.Button(ext_btn_frame, text="−", width=3, command=self._remove_ext).pack(side=tk.LEFT, padx=(2, 0))

        # Filtro por extensão (incluir apenas)
        filter_frame = ttk.LabelFrame(right_frame, text="🔍 Filtrar por extensão", padding=4)
        filter_frame.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(filter_frame, text="Ex: .py .ts .js (vazio = todas)").pack(anchor=tk.W)
        self.filtro_ext = ttk.Entry(filter_frame)
        self.filtro_ext.pack(fill=tk.X, pady=(2, 0))

        # Opções de saída
        opts_frame = ttk.LabelFrame(right_frame, text="⚙️ Opções de saída", padding=4)
        opts_frame.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(opts_frame, text="Formato:").pack(anchor=tk.W)
        fmt_frame = ttk.Frame(opts_frame)
        fmt_frame.pack(fill=tk.X, pady=(2, 4))
        ttk.Radiobutton(fmt_frame, text="Markdown (.md)", variable=self.formato_saida, value='md').pack(side=tk.LEFT)
        ttk.Radiobutton(fmt_frame, text="Texto (.txt)", variable=self.formato_saida, value='txt').pack(side=tk.LEFT, padx=(8, 0))

        ttk.Checkbutton(opts_frame, text="Incluir árvore do projeto", variable=self.incluir_arvore).pack(anchor=tk.W)

        # Botão de extração
        extract_btn = ttk.Button(right_frame, text="🚀 Extrair arquivos selecionados",
                                  command=self._extrair)
        extract_btn.pack(fill=tk.X, pady=(6, 0), ipady=6)

        # --- Barra de status ---
        status_frame = ttk.Frame(self, padding=(8, 4))
        status_frame.pack(fill=tk.X)

        self.status_label = ttk.Label(status_frame, text="Selecione uma pasta para começar.")
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.progress = ttk.Progressbar(status_frame, length=200, mode='determinate')
        self.progress.pack(side=tk.RIGHT)

    # ── Escolher pasta e popular árvore ──────────────────────

    def _carregar_path_colado(self):
        """Carrega o projeto a partir de um caminho colado/digitado no campo."""
        path = self.caminho_projeto.get().strip()
        if not path:
            messagebox.showwarning("Atenção", "Cole ou digite o caminho da pasta do projeto.")
            return
        # Expande ~ e variáveis de ambiente
        path = os.path.expanduser(path)
        path = os.path.expandvars(path)
        if not os.path.isdir(path):
            messagebox.showerror("Erro", f"O caminho não é uma pasta válida:\n\n{path}")
            return
        self.caminho_projeto.set(path)
        self._popular_arvore(path)

    def _escolher_pasta(self):
        path = filedialog.askdirectory(title="Selecione a pasta do projeto")
        if not path:
            return
        self.caminho_projeto.set(path)
        self._popular_arvore(path)

    def _recarregar(self):
        caminho = self.caminho_projeto.get()
        if caminho:
            self._popular_arvore(caminho)

    def _popular_arvore(self, caminho):
        # Limpa árvore atual
        self.tree.delete(*self.tree.get_children())
        self.checked.clear()
        self.item_path.clear()
        self.item_is_dir.clear()

        # Limpa resultado anterior
        self.resultado_conteudo = ""
        self._set_result_text("Selecione um arquivo para preview ou extraia para ver o resultado.")
        self.btn_copiar.config(state=tk.DISABLED)
        self.btn_salvar.config(state=tk.DISABLED)

        dirs_ignorados = set(self.dirs_listbox.get(0, tk.END))
        exts_ignoradas = set(self.ext_listbox.get(0, tk.END))

        # Filtro opcional de extensões
        filtro_text = self.filtro_ext.get().strip()
        filtro_exts = set(filtro_text.split()) if filtro_text else None

        self.status_label.config(text="Carregando arquivos…")
        self.update_idletasks()

        count = self._inserir_no("", caminho, dirs_ignorados, exts_ignoradas, filtro_exts)

        self.status_label.config(text=f"{count} arquivo(s) encontrado(s). Marque/desmarque e clique em Extrair.")
        self._atualizar_contagem()

    def _inserir_no(self, parent_id, caminho, dirs_ignorados, exts_ignoradas, filtro_exts):
        """Insere nós recursivamente. Retorna quantidade de arquivos."""
        count = 0
        try:
            entries = sorted(os.scandir(caminho), key=lambda e: (not e.is_dir(), e.name.lower()))
        except PermissionError:
            return 0

        for entry in entries:
            if entry.is_dir():
                if entry.name in dirs_ignorados:
                    continue
                node_id = self.tree.insert(parent_id, tk.END, text=f"{CHECK} 📁 {entry.name}", open=False)
                self.checked[node_id] = True
                self.item_path[node_id] = entry.path
                self.item_is_dir[node_id] = True
                count += self._inserir_no(node_id, entry.path, dirs_ignorados, exts_ignoradas, filtro_exts)
            else:
                ext = os.path.splitext(entry.name)[1].lower()
                if ext in exts_ignoradas:
                    continue
                if filtro_exts and ext not in filtro_exts:
                    continue
                node_id = self.tree.insert(parent_id, tk.END, text=f"{CHECK} 📄 {entry.name}")
                self.checked[node_id] = True
                self.item_path[node_id] = entry.path
                self.item_is_dir[node_id] = False
                count += 1

        # Remove pastas vazias da árvore
        if parent_id and self.item_is_dir.get(parent_id) and not self.tree.get_children(parent_id):
            self.tree.delete(parent_id)
            self.checked.pop(parent_id, None)
            self.item_path.pop(parent_id, None)
            self.item_is_dir.pop(parent_id, None)
            return 0

        return count

    # ── Clique na árvore (toggle check) ─────────────────────

    def _on_tree_click(self, event):
        item = self.tree.identify_row(event.y)
        if not item:
            return

        # Checa se o clique foi na região do ícone/texto (toggle) ou mais à direita
        region = self.tree.identify_region(event.x, event.y)
        if region in ("tree", "cell"):
            # Toggle check
            novo_estado = not self.checked.get(item, True)
            self._set_check(item, novo_estado)
            self._atualizar_contagem()

    def _on_tree_select(self, event):
        """Quando um item é selecionado, mostra preview se for arquivo."""
        # Só mostra preview se ainda não extraiu (para não sobrescrever o resultado)
        if self.resultado_conteudo:
            return
        sel = self.tree.selection()
        if not sel:
            return
        item = sel[0]
        if not self.item_is_dir.get(item, False):
            self._mostrar_preview(item)
        else:
            self._set_result_text("Selecione um arquivo para preview ou extraia para ver o resultado.")

    def _mostrar_preview(self, item):
        """Carrega e mostra o conteúdo do arquivo no painel central (modo preview)."""
        caminho = self.item_path.get(item)
        if not caminho:
            return

        caminho_relativo = os.path.relpath(caminho, self.caminho_projeto.get())
        try:
            with open(caminho, 'r', encoding='utf-8') as f:
                conteudo = f.read()

            MAX_PREVIEW = 50000
            truncado = False
            if len(conteudo) > MAX_PREVIEW:
                conteudo = conteudo[:MAX_PREVIEW]
                truncado = True

            self.result_label.config(text=f"👁️ Preview: {caminho_relativo}")
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert("1.0", conteudo)
            if truncado:
                self.result_text.insert(tk.END, f"\n\n... [TRUNCADO - {MAX_PREVIEW} caracteres] ...")
            self.result_text.config(state=tk.DISABLED)
            self.result_text.yview_moveto(0)

            # No modo preview, desabilita copiar/salvar (ainda não é resultado)
            self.btn_copiar.config(state=tk.DISABLED)
            self.btn_salvar.config(state=tk.DISABLED)

        except UnicodeDecodeError:
            self._set_result_text(f"⚠️ {caminho_relativo} — Arquivo binário")
        except Exception as e:
            self._set_result_text(f"❌ Erro ao ler {caminho_relativo}: {e}")

    def _set_result_text(self, mensagem="", conteudo=""):
        """Helper para definir texto no painel central."""
        self.result_label.config(text=mensagem)
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        if conteudo:
            self.result_text.insert("1.0", conteudo)
        self.result_text.config(state=tk.DISABLED)

    def _set_check(self, item, estado):
        """Define check para o item e todos os filhos recursivamente."""
        self.checked[item] = estado
        marca = CHECK if estado else UNCHECK
        texto_atual = self.tree.item(item, "text")
        # Substitui o primeiro caractere (☑ ou ☐)
        novo_texto = marca + texto_atual[1:]
        self.tree.item(item, text=novo_texto)

        for child in self.tree.get_children(item):
            self._set_check(child, estado)

    def _marcar_tudo(self):
        for item in self.tree.get_children():
            self._set_check(item, True)
        self._atualizar_contagem()

    def _desmarcar_tudo(self):
        for item in self.tree.get_children():
            self._set_check(item, False)
        self._atualizar_contagem()

    def _inverter_selecao(self):
        """Inverte a seleção de todos os arquivos (não pastas)."""
        for iid in list(self.checked.keys()):
            if not self.item_is_dir.get(iid, False):
                novo_estado = not self.checked[iid]
                self.checked[iid] = novo_estado
                marca = CHECK if novo_estado else UNCHECK
                texto_atual = self.tree.item(iid, "text")
                novo_texto = marca + texto_atual[1:]
                self.tree.item(iid, text=novo_texto)
        self._atualizar_contagem()

    def _atualizar_contagem(self):
        total = sum(1 for iid, chk in self.checked.items() if chk and not self.item_is_dir.get(iid, False))
        self.contagem_label.config(text=f"{total} selecionado(s)")
        self.status_label.config(text=f"{total} arquivo(s) selecionado(s).")

    # ── Busca na árvore ──────────────────────────────────────

    def _on_busca_changed(self, *args):
        """Filtra a árvore mostrando/escondendo itens conforme o termo de busca."""
        termo = self.busca_var.get().strip().lower()
        if not termo:
            # Mostra tudo (desfaz o filtro): recarrega a árvore
            caminho = self.caminho_projeto.get()
            if caminho:
                self._popular_arvore(caminho)
            return

        # Percorre todos os itens e esconde/mostra conforme o nome
        self._filtrar_item("", termo)

    def _filtrar_item(self, parent, termo):
        """Retorna True se algum filho corresponde ao termo."""
        tem_match = False
        for item in self.tree.get_children(parent):
            nome = self.tree.item(item, "text").lower()
            is_dir = self.item_is_dir.get(item, False)

            if is_dir:
                filhos_match = self._filtrar_item(item, termo)
                if filhos_match:
                    self.tree.item(item, open=True)
                    tem_match = True
                else:
                    # Esconder pastas sem match (detach)
                    pass
            else:
                if termo in nome:
                    tem_match = True
                else:
                    pass

        return tem_match

    # ── Gerenciar listas de ignorados ────────────────────────

    def _add_dir(self):
        val = self.dir_entry.get().strip()
        if val and val not in self.dirs_listbox.get(0, tk.END):
            self.dirs_listbox.insert(tk.END, val)
            self.dir_entry.delete(0, tk.END)

    def _remove_dir(self):
        sel = self.dirs_listbox.curselection()
        if sel:
            self.dirs_listbox.delete(sel[0])

    def _add_ext(self):
        val = self.ext_entry.get().strip()
        if not val.startswith('.'):
            val = '.' + val
        if val and val not in self.ext_listbox.get(0, tk.END):
            self.ext_listbox.insert(tk.END, val)
            self.ext_entry.delete(0, tk.END)

    def _remove_ext(self):
        sel = self.ext_listbox.curselection()
        if sel:
            self.ext_listbox.delete(sel[0])

    # ── Extração ─────────────────────────────────────────────

    def _extrair(self):
        caminho = self.caminho_projeto.get()
        if not caminho:
            messagebox.showwarning("Atenção", "Selecione uma pasta do projeto primeiro!")
            return

        # Coleta arquivos selecionados (apenas arquivos, não pastas)
        arquivos = [
            self.item_path[iid]
            for iid, marcado in self.checked.items()
            if marcado and not self.item_is_dir.get(iid, False)
        ]

        if not arquivos:
            messagebox.showwarning("Atenção", "Nenhum arquivo selecionado!")
            return

        formato = self.formato_saida.get()
        incluir_arvore = self.incluir_arvore.get()

        # Desabilita botões durante extração
        self.status_label.config(text="Extraindo…")
        self.progress['value'] = 0
        self.progress['maximum'] = len(arquivos)
        self.result_label.config(text="⏳ Extraindo…")
        self.btn_copiar.config(state=tk.DISABLED)
        self.btn_salvar.config(state=tk.DISABLED)
        self.update_idletasks()

        def run():
            def progresso(atual, total, nome):
                self.after(0, lambda a=atual, t=total, n=nome: self._atualizar_progresso(a, t, n))

            resultado = extrair_arquivos(
                arquivos, caminho,
                callback_progresso=progresso,
                formato=formato,
                incluir_arvore=incluir_arvore
            )
            self.after(0, lambda: self._extracao_concluida(resultado, len(arquivos)))

        threading.Thread(target=run, daemon=True).start()

    def _atualizar_progresso(self, atual, total, nome):
        self.progress['value'] = atual
        self.status_label.config(text=f"Extraindo ({atual}/{total}): {nome}")
        self.update_idletasks()

    def _extracao_concluida(self, resultado, total):
        self.resultado_conteudo = resultado
        self.progress['value'] = self.progress['maximum']

        # Mostra resultado no painel central
        self.result_label.config(text=f"✅ Resultado da extração — {total} arquivo(s) — Pronto para copiar!")
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", resultado)
        self.result_text.config(state=tk.DISABLED)
        self.result_text.yview_moveto(0)

        # Habilita botões de copiar e salvar
        self.btn_copiar.config(state=tk.NORMAL)
        self.btn_salvar.config(state=tk.NORMAL)

        self.status_label.config(text=f"✅ {total} arquivo(s) extraído(s) — Use '📋 Copiar tudo' para copiar para a área de transferência.")

    def _copiar_resultado(self):
        """Copia o resultado da extração para a área de transferência."""
        if not self.resultado_conteudo:
            return
        self.clipboard_clear()
        self.clipboard_append(self.resultado_conteudo)
        self.update()  # Necessário para manter no clipboard

        # Feedback visual
        self.btn_copiar.config(text="✅ Copiado!")
        self.status_label.config(text="📋 Conteúdo copiado para a área de transferência!")
        self.after(2000, lambda: self.btn_copiar.config(text="📋 Copiar tudo"))

    def _salvar_resultado(self):
        """Salva o resultado em um arquivo (opção secundária)."""
        if not self.resultado_conteudo:
            return

        formato = self.formato_saida.get()
        ext_padrao = '.md' if formato == 'md' else '.txt'

        arquivo_saida = filedialog.asksaveasfilename(
            title="Salvar arquivo de saída",
            defaultextension=ext_padrao,
            initialfile=f"codigo_completo{ext_padrao}",
            filetypes=[("Markdown", "*.md"), ("Arquivo de texto", "*.txt"), ("Todos", "*.*")],
        )
        if not arquivo_saida:
            return

        with open(arquivo_saida, 'w', encoding='utf-8') as f:
            f.write(self.resultado_conteudo)

        self.status_label.config(text=f"💾 Salvo em: {arquivo_saida}")
        messagebox.showinfo("Salvo", f"Arquivo salvo em:\n\n{arquivo_saida}")


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = App()
    app.mainloop()


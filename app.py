import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from datetime import datetime

from banco import Banco
from cliente import Cliente

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Índices da tupla retornada pelo banco
# (0)id, (1)numero_processo, (2)tem_processo,
# (3)nome, (4)cpf, (5)rg,
# (6)telefone, (7)whatsapp, (8)email,
# (9)cep, (10)endereco, (11)numero, (12)bairro, (13)cidade, (14)estado,
# (15)status_processo, (16)observacoes, (17)data_cadastro


# ══════════════════════════════════════════════════════════════════════════════
# Janela de Cadastro / Edição
# ══════════════════════════════════════════════════════════════════════════════
class JanelaCadastro(ctk.CTkToplevel):

    CAMPOS_PESSOAIS = [
        ("Nome *",    "nome"),
        ("CPF",       "cpf"),
        ("RG",        "rg"),
        ("Telefone",  "telefone"),
        ("WhatsApp",  "whatsapp"),
        ("E-mail",    "email"),
        ("CEP",       "cep"),
        ("Endereço",  "endereco"),
        ("Número",    "numero"),
        ("Bairro",    "bairro"),
        ("Cidade",    "cidade"),
        ("Estado",    "estado"),
    ]

    def __init__(self, master, bd: Banco, id_cliente=None, tem_processo=True, ao_salvar=None):
        super().__init__(master)

        self.bd           = bd
        self.id_cliente   = id_cliente
        self.ao_salvar    = ao_salvar
        self._tem_processo = tem_processo

        titulo = "Editar Cliente" if id_cliente else "Novo Cliente"
        self.title(titulo)
        self.geometry("500x740")
        self.resizable(False, False)
        self.grab_set()

        self._construir()

        if id_cliente:
            self._preencher(id_cliente)

    def _construir(self):
        self.entries = {}

        scroll = ctk.CTkScrollableFrame(self, label_text="Dados do Cliente")
        scroll.pack(fill="both", expand=True, padx=16, pady=(16, 8))

        # Número de processo
        ctk.CTkLabel(scroll, text="Número do Processo", anchor="w").pack(fill="x", pady=(6, 0))
        frame_proc = ctk.CTkFrame(scroll, fg_color="transparent")
        frame_proc.pack(fill="x")

        self.entry_processo = ctk.CTkEntry(frame_proc, placeholder_text="Ex: 0001234-56.2024.8.19.0001")
        self.entry_processo.pack(side="left", fill="x", expand=True)

        self.var_sem_processo = ctk.BooleanVar(value=not self._tem_processo)
        self.chk_sem = ctk.CTkCheckBox(
            frame_proc, text="Sem processo",
            variable=self.var_sem_processo,
            command=self._toggle_processo
        )
        self.chk_sem.pack(side="left", padx=(8, 0))

        # Status do processo
        ctk.CTkLabel(scroll, text="Status do Processo", anchor="w").pack(fill="x", pady=(10, 0))
        self.entry_status = ctk.CTkEntry(scroll, placeholder_text="Ex: Em andamento, Aguardando documentos...")
        self.entry_status.pack(fill="x")

        ctk.CTkLabel(scroll, text="─" * 60, text_color="gray40").pack(fill="x", pady=(10, 4))

        # Campos pessoais
        for label, chave in self.CAMPOS_PESSOAIS:
            ctk.CTkLabel(scroll, text=label, anchor="w").pack(fill="x", pady=(4, 0))
            e = ctk.CTkEntry(scroll, placeholder_text=label)
            e.pack(fill="x")
            self.entries[chave] = e

        ctk.CTkLabel(scroll, text="Observações", anchor="w").pack(fill="x", pady=(8, 0))
        self.txt_obs = ctk.CTkTextbox(scroll, height=70)
        self.txt_obs.pack(fill="x")

        # Botões
        frame_btn = ctk.CTkFrame(self, fg_color="transparent")
        frame_btn.pack(fill="x", padx=16, pady=8)

        ctk.CTkButton(frame_btn, text="Salvar", command=self._salvar).pack(side="left", expand=True, padx=4)
        ctk.CTkButton(frame_btn, text="Cancelar", command=self.destroy,
                      fg_color="gray40", hover_color="gray30").pack(side="left", expand=True, padx=4)

        self._toggle_processo()

    def _toggle_processo(self):
        if self.var_sem_processo.get():
            self.entry_processo.configure(state="disabled", placeholder_text="ID gerado automaticamente")
            self.entry_processo.delete(0, "end")
        else:
            self.entry_processo.configure(state="normal", placeholder_text="Ex: 0001234-56.2024.8.19.0001")

    def _preencher(self, id_cliente):
        dados = self.bd.buscar_por_id(id_cliente)
        if not dados:
            return

        # numero_processo
        self.entry_processo.configure(state="normal")
        self.entry_processo.delete(0, "end")
        self.entry_processo.insert(0, dados[1] or "")

        # tem_processo
        sem = (dados[2] == 0)
        self.var_sem_processo.set(sem)
        self._toggle_processo()

        # status
        self.entry_status.delete(0, "end")
        self.entry_status.insert(0, dados[15] or "")

        # campos pessoais: nome=3, cpf=4, rg=5, tel=6, wpp=7, email=8,
        #                  cep=9, end=10, num=11, bairro=12, cidade=13, estado=14
        mapa = [("nome",3),("cpf",4),("rg",5),("telefone",6),("whatsapp",7),
                ("email",8),("cep",9),("endereco",10),("numero",11),
                ("bairro",12),("cidade",13),("estado",14)]

        for chave, idx in mapa:
            self.entries[chave].delete(0, "end")
            self.entries[chave].insert(0, dados[idx] or "")

        self.txt_obs.delete("1.0", "end")
        self.txt_obs.insert("1.0", dados[16] or "")

    def _salvar(self):
        nome = self.entries["nome"].get().strip()
        if not nome:
            messagebox.showwarning("Atenção", "O campo Nome é obrigatório.", parent=self)
            return

        sem_processo = self.var_sem_processo.get()
        num_processo = self.entry_processo.get().strip() if not sem_processo else None

        if not sem_processo and not num_processo:
            confirma = messagebox.askyesno(
                "Número de processo",
                "O número de processo está vazio.\nDeseja continuar sem informar?",
                parent=self
            )
            if not confirma:
                return

        cliente = Cliente(
            nome             = nome,
            cpf              = self.entries["cpf"].get().strip(),
            rg               = self.entries["rg"].get().strip(),
            telefone         = self.entries["telefone"].get().strip(),
            whatsapp         = self.entries["whatsapp"].get().strip(),
            email            = self.entries["email"].get().strip(),
            cep              = self.entries["cep"].get().strip(),
            endereco         = self.entries["endereco"].get().strip(),
            numero           = self.entries["numero"].get().strip(),
            bairro           = self.entries["bairro"].get().strip(),
            cidade           = self.entries["cidade"].get().strip(),
            estado           = self.entries["estado"].get().strip(),
            status_processo  = self.entry_status.get().strip(),
            observacoes      = self.txt_obs.get("1.0", "end").strip(),
            numero_processo  = num_processo,
            tem_processo     = 0 if sem_processo else 1,
        )

        try:
            if self.id_cliente:
                self.bd.atualizar(self.id_cliente, cliente)
                messagebox.showinfo("Sucesso", "Cliente atualizado!", parent=self)
            else:
                self.bd.inserir(cliente)
                messagebox.showinfo("Sucesso", "Cliente cadastrado!", parent=self)
        except Exception as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return

        if self.ao_salvar:
            self.ao_salvar()
        self.destroy()


# ══════════════════════════════════════════════════════════════════════════════
# Janela — Clientes sem processo
# ══════════════════════════════════════════════════════════════════════════════
class JanelaSemProcesso(ctk.CTkToplevel):

    COLUNAS = ("ID Interno", "Nome", "CPF", "Telefone", "Status", "Cadastro")

    def __init__(self, master, bd: Banco):
        super().__init__(master)
        self.bd = bd
        self.title("Clientes sem Número de Processo")
        self.geometry("860x480")
        self.grab_set()
        self._construir()
        self._atualizar_lista()

    def _construir(self):
        topo = ctk.CTkFrame(self, height=48, corner_radius=0)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        ctk.CTkLabel(topo, text="👤  Clientes sem Número de Processo",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=12)
        ctk.CTkButton(topo, text="+ Novo", width=100,
                      command=self._cadastrar).pack(side="right", padx=8, pady=6)

        frame_busca = ctk.CTkFrame(self, fg_color="transparent")
        frame_busca.pack(fill="x", padx=10, pady=(6, 2))
        self.entry_busca = ctk.CTkEntry(frame_busca, placeholder_text="🔍  Pesquisar...", height=32)
        self.entry_busca.pack(fill="x")
        self.entry_busca.bind("<KeyRelease>", lambda e: self._pesquisar())

        frame_tab = ctk.CTkFrame(self)
        frame_tab.pack(fill="both", expand=True, padx=10, pady=4)

        style = ttk.Style()
        style.configure("SP.Treeview",
                        background="#2b2b2b", foreground="white",
                        fieldbackground="#2b2b2b", rowheight=26,
                        font=("Segoe UI", 10))
        style.configure("SP.Treeview.Heading",
                        background="#1f6aa5", foreground="white",
                        font=("Segoe UI", 10, "bold"))
        style.map("SP.Treeview", background=[("selected", "#1f6aa5")])

        self.tree = ttk.Treeview(frame_tab, columns=self.COLUNAS,
                                 show="headings", selectmode="browse", style="SP.Treeview")

        larguras = [80, 220, 120, 120, 160, 110]
        for col, larg in zip(self.COLUNAS, larguras):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=larg, anchor="w" if col == "Nome" else "center")

        sy = ttk.Scrollbar(frame_tab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=sy.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        frame_tab.grid_rowconfigure(0, weight=1)
        frame_tab.grid_columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", lambda e: self._editar())

        rodape = ctk.CTkFrame(self, height=44, corner_radius=0)
        rodape.pack(fill="x")
        rodape.pack_propagate(False)
        self.lbl_status = ctk.CTkLabel(rodape, text="", text_color="gray70")
        self.lbl_status.pack(side="left", padx=10)
        ctk.CTkButton(rodape, text="🗑 Excluir", width=90,
                      fg_color="#c0392b", hover_color="#a93226",
                      command=self._excluir).pack(side="right", padx=6, pady=4)
        ctk.CTkButton(rodape, text="✏ Editar", width=90,
                      command=self._editar).pack(side="right", padx=4, pady=4)

    def _atualizar_lista(self, clientes=None):
        self.tree.delete(*self.tree.get_children())
        dados = clientes if clientes is not None else self.bd.listar_clientes(tem_processo=0)
        for c in dados:
            data_fmt = c[17][:10] if c[17] else ""
            self.tree.insert("", "end", iid=c[0], values=(
                f"ID-{c[0]}", c[3], "***", "***", c[15] or "-", data_fmt
            ))
        total = len(dados)
        self.lbl_status.configure(text=f"{total} cliente(s)")

    def _pesquisar(self):
        termo = self.entry_busca.get().strip()
        resultado = self.bd.buscar_por_nome(termo, tem_processo=0) if termo else self.bd.listar_clientes(tem_processo=0)
        self._atualizar_lista(resultado)

    def _selecionado(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Atenção", "Selecione um cliente.", parent=self)
            return None
        return int(sel[0])

    def _cadastrar(self):
        JanelaCadastro(self, self.bd, tem_processo=False, ao_salvar=self._atualizar_lista)

    def _editar(self):
        id_cli = self._selecionado()
        if id_cli:
            JanelaCadastro(self, self.bd, id_cliente=id_cli, ao_salvar=self._atualizar_lista)

    def _excluir(self):
        id_cli = self._selecionado()
        if not id_cli:
            return
        dados = self.bd.buscar_por_id(id_cli)
        nome = dados[3] if dados else f"ID {id_cli}"
        if messagebox.askyesno("Confirmar", f"Excluir cliente:\n\n{nome}?", parent=self):
            self.bd.excluir_cliente(id_cli)
            self._atualizar_lista()


# ══════════════════════════════════════════════════════════════════════════════
# App Principal
# ══════════════════════════════════════════════════════════════════════════════
class App(ctk.CTk):

    # Apenas colunas visíveis na tabela principal
    COLUNAS = ("Nº Processo", "Nome", "CPF", "Telefone", "E-mail", "Status", "Cadastro")

    def __init__(self):
        super().__init__()
        self.bd = Banco()
        self.title("Gestão de Clientes")
        self.geometry("1100x620")
        self.minsize(900, 500)
        self._construir_ui()
        self._atualizar_lista()

    def _construir_ui(self):

        # Topo
        topo = ctk.CTkFrame(self, height=56, corner_radius=0)
        topo.pack(fill="x")
        topo.pack_propagate(False)

        ctk.CTkLabel(topo, text="⚖  Gestão de Clientes",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=16)

        ctk.CTkButton(topo, text="👤 Sem Processo", width=140, fg_color="gray40",
                      hover_color="gray30",
                      command=self._abrir_sem_processo).pack(side="right", padx=4, pady=8)

        ctk.CTkButton(topo, text="+ Novo Cliente", width=140,
                      command=self._abrir_cadastro).pack(side="right", padx=4, pady=8)

        # Barra de busca
        frame_busca = ctk.CTkFrame(self, fg_color="transparent")
        frame_busca.pack(fill="x", padx=12, pady=(8, 4))

        self.entry_busca = ctk.CTkEntry(
            frame_busca,
            placeholder_text="🔍  Pesquisar por nome, nº processo ou CPF...",
            height=36
        )
        self.entry_busca.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_busca.bind("<KeyRelease>", lambda e: self._pesquisar())

        ctk.CTkButton(frame_busca, text="Limpar", width=80, fg_color="gray40",
                      hover_color="gray30", command=self._limpar_busca).pack(side="left")

        # Tabela
        frame_tabela = ctk.CTkFrame(self)
        frame_tabela.pack(fill="both", expand=True, padx=12, pady=(4, 0))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="#2b2b2b", foreground="white",
                        fieldbackground="#2b2b2b", rowheight=28,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background="#1f6aa5", foreground="white",
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#1f6aa5")])

        self.tree = ttk.Treeview(frame_tabela, columns=self.COLUNAS,
                                 show="headings", selectmode="browse")

        larguras = [180, 200, 90, 110, 170, 160, 100]
        for col, larg in zip(self.COLUNAS, larguras):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=larg, anchor="w" if col in ("Nome", "Status") else "center")

        sy = ttk.Scrollbar(frame_tabela, orient="vertical",   command=self.tree.yview)
        sx = ttk.Scrollbar(frame_tabela, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=sy.set, xscroll=sx.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        frame_tabela.grid_rowconfigure(0, weight=1)
        frame_tabela.grid_columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", lambda e: self._abrir_edicao())

        # Rodapé
        rodape = ctk.CTkFrame(self, height=48, corner_radius=0)
        rodape.pack(fill="x")
        rodape.pack_propagate(False)

        self.lbl_status = ctk.CTkLabel(rodape, text="", text_color="gray70")
        self.lbl_status.pack(side="left", padx=12)

        ctk.CTkButton(rodape, text="📊 Exportar Excel", width=150,
                      command=self._exportar_excel).pack(side="right", padx=4, pady=6)
        ctk.CTkButton(rodape, text="🗑 Excluir", width=100,
                      fg_color="#c0392b", hover_color="#a93226",
                      command=self._excluir).pack(side="right", padx=4, pady=6)
        ctk.CTkButton(rodape, text="✏ Editar", width=100,
                      command=self._abrir_edicao).pack(side="right", padx=4, pady=6)

    # ── Lista ─────────────────────────────────────────────────────────────────
    def _atualizar_lista(self, clientes=None):
        self.tree.delete(*self.tree.get_children())

        # Apenas clientes COM processo na tabela principal
        dados = clientes if clientes is not None else self.bd.listar_clientes(tem_processo=1)

        for c in dados:
            data_fmt   = c[17][:10] if c[17] else ""
            num_proc   = c[1] or "-"
            # Dados sensíveis mascarados
            self.tree.insert("", "end", iid=c[0], values=(
                num_proc,
                c[3],          # nome — visível
                "***",         # cpf
                "***",         # telefone
                "***",         # email
                c[15] or "-",  # status — visível
                data_fmt,
            ))

        total = len(dados)
        self.lbl_status.configure(
            text=f"{total} cliente{'s' if total != 1 else ''} com processo"
        )

    def _pesquisar(self):
        termo = self.entry_busca.get().strip()
        resultado = (self.bd.buscar_por_nome(termo, tem_processo=1)
                     if termo else self.bd.listar_clientes(tem_processo=1))
        self._atualizar_lista(resultado)

    def _limpar_busca(self):
        self.entry_busca.delete(0, "end")
        self._atualizar_lista()

    def _selecionado(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Atenção", "Selecione um cliente na lista.")
            return None
        return int(sel[0])

    # ── Ações ─────────────────────────────────────────────────────────────────
    def _abrir_cadastro(self):
        JanelaCadastro(self, self.bd, tem_processo=True, ao_salvar=self._atualizar_lista)

    def _abrir_edicao(self):
        id_cli = self._selecionado()
        if id_cli:
            JanelaCadastro(self, self.bd, id_cliente=id_cli, ao_salvar=self._atualizar_lista)

    def _excluir(self):
        id_cli = self._selecionado()
        if not id_cli:
            return
        dados = self.bd.buscar_por_id(id_cli)
        nome  = dados[3] if dados else f"ID {id_cli}"
        if messagebox.askyesno("Confirmar exclusão",
                               f"Tem certeza que deseja excluir:\n\n{nome}?\n\nEssa ação não pode ser desfeita."):
            self.bd.excluir_cliente(id_cli)
            self._atualizar_lista()

    def _abrir_sem_processo(self):
        JanelaSemProcesso(self, self.bd)

    # ── Exportar Excel (mostra dados reais) ───────────────────────────────────
    def _exportar_excel(self):
        clientes = self.bd.listar_clientes()
        if not clientes:
            messagebox.showinfo("Aviso", "Nenhum cliente para exportar.")
            return

        caminho = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        if not caminho:
            return

        colunas = ["ID", "Nº Processo", "Tem Processo", "Nome", "CPF", "RG",
                   "Telefone", "WhatsApp", "E-mail", "CEP", "Endereço",
                   "Número", "Bairro", "Cidade", "Estado",
                   "Status Processo", "Observações", "Data Cadastro"]

        df = pd.DataFrame(clientes, columns=colunas)
        df["Tem Processo"] = df["Tem Processo"].map({1: "Sim", 0: "Não"})

        with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Clientes")
            ws = writer.sheets["Clientes"]
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)

        messagebox.showinfo("Sucesso", f"Arquivo exportado:\n{caminho}")


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = App()
    app.mainloop()

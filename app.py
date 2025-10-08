# Warny Palhares - Projeto Final
# Ficheiro: app.py
#
# Professor, este é o ficheiro principal da aplicação, onde a interface
# gráfica, construída com Tkinter, ganha vida. A minha abordagem foi criar
# uma estrutura organizada em abas, onde cada secção da aplicação
# tem o seu espaço e responsabilidade.

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database_manager as db
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
from tkcalendar import DateEntry
import os
from datetime import datetime


# A classe principal da aplicação, que encapsula toda a interface e a sua lógica.
class AppGestaoFrota:
    # O construtor, onde a janela principal e as abas são inicializadas.
    def __init__(self, root):
        self.root = root

        # O sistema de abas (Notebook) foi a minha escolha para separar as secções.
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        self.tab_dashboard = ttk.Frame(self.notebook)
        self.tab_veiculos = ttk.Frame(self.notebook)
        self.tab_clientes = ttk.Frame(self.notebook)
        self.tab_reservas = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_dashboard, text='Dashboard')
        self.notebook.add(self.tab_veiculos, text='Veículos')
        self.notebook.add(self.tab_clientes, text='Clientes')
        self.notebook.add(self.tab_reservas, text='Reservas')

        # Implementei uma barra de scroll no dashboard para garantir que a interface
        # se mantém funcional, mesmo que a quantidade de dados nos alertas aumente.
        canvas_dash = tk.Canvas(self.tab_dashboard)
        scrollbar_dash = ttk.Scrollbar(self.tab_dashboard, orient="vertical", command=canvas_dash.yview)
        self.frame_dash_scroll = ttk.Frame(canvas_dash)
        self.frame_dash_scroll.bind(
            "<Configure>",
            lambda e: canvas_dash.configure(
                scrollregion=canvas_dash.bbox("all")
            )
        )
        canvas_dash.create_window((0, 0), window=self.frame_dash_scroll, anchor="nw")
        canvas_dash.configure(yscrollcommand=scrollbar_dash.set)
        canvas_dash.pack(side="left", fill="both", expand=True)
        scrollbar_dash.pack(side="right", fill="y")

        # Chamo os métodos que constroem o conteúdo de cada uma das abas.
        self.criar_aba_dashboard()
        self.criar_aba_veiculos()
        self.criar_aba_clientes()
        self.criar_aba_reservas()

        # No final da inicialização, carrego todos os dados da base de dados pela primeira vez.
        self.atualizar_todas_tabelas()

    # Método responsável por construir todos os elementos visuais do Dashboard.
    def criar_aba_dashboard(self):
        style = ttk.Style()
        style.configure("Reservas.TLabelframe", background="#fff8c6")
        style.configure("Reservas.TLabelframe.Label", font=('Calibri', 12, 'bold'), foreground="#333333",
                        background="#fff8c6")

        # A organização do dashboard foi feita em linhas para um layout mais controlado.
        linha1 = ttk.Frame(self.frame_dash_scroll)
        linha1.pack(fill='x', padx=12, pady=4)
        alertas_frame = ttk.LabelFrame(linha1, text="Alertas do Sistema")
        alertas_frame.pack(side=tk.LEFT, fill="both", expand=True, padx=6, pady=2)
        self.alerta_stock_label = ttk.Label(alertas_frame, text="", foreground="red", font=('Calibri', 10, 'bold'))
        self.alerta_stock_label.pack(pady=4, padx=5, fill="x")
        btn_exibir_grafico = ttk.Button(linha1, text="Mostrar Gráfico da Frota", command=self.exibir_grafico_frota)
        btn_exibir_grafico.pack(side=tk.LEFT, padx=16)

        linha2 = ttk.Frame(self.frame_dash_scroll)
        linha2.pack(fill='x', padx=12, pady=4)
        revisao_frame = ttk.LabelFrame(linha2, text="Veículos com Revisão Próxima (5 dias)")
        revisao_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)
        legalizacao_frame = ttk.LabelFrame(linha2, text="Veículos com Legalização Próxima (15 dias)")
        legalizacao_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)

        colunas_revisao = ('id', 'marca', 'modelo', 'data_proxima_revisao')
        self.tree_alertas_revisao = ttk.Treeview(revisao_frame, columns=colunas_revisao, show="headings", height=6)
        for col in colunas_revisao:
            largura = 60 if col == "id" else 160
            self.tree_alertas_revisao.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_alertas_revisao.column(col, width=largura, anchor=tk.CENTER)
        self.tree_alertas_revisao.pack(fill='both', expand=True)

        colunas_legalizacao = ('id', 'marca', 'modelo', 'data_proxima_legalizacao')
        self.tree_alertas_legalizacao = ttk.Treeview(legalizacao_frame, columns=colunas_legalizacao, show="headings",
                                                     height=6)
        for col in colunas_legalizacao:
            largura = 60 if col == "id" else 160
            self.tree_alertas_legalizacao.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_alertas_legalizacao.column(col, width=largura, anchor=tk.CENTER)
        self.tree_alertas_legalizacao.pack(fill='both', expand=True)

        linha3 = ttk.Frame(self.frame_dash_scroll)
        linha3.pack(fill='x', padx=12, pady=4)
        quant_frame = ttk.LabelFrame(linha3, text="Qt Veículos Disponíveis por Tipo/Categoria")
        quant_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)
        alugados_frame = ttk.LabelFrame(linha3, text="Veículos Alugados (dias restantes)")
        alugados_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)

        colunas_quant = ('tipo', 'categoria', 'quantidade')
        self.tree_quant = ttk.Treeview(quant_frame, columns=colunas_quant, show='headings', height=6)
        for col in colunas_quant:
            self.tree_quant.heading(col, text=col.capitalize())
            self.tree_quant.column(col, width=140, anchor=tk.CENTER)
        self.tree_quant.pack(fill="both", expand=True)

        colunas_alugados = ('id', 'marca', 'modelo', 'data_fim', 'dias_restantes')
        self.tree_alugados = ttk.Treeview(alugados_frame, columns=colunas_alugados, show="headings", height=6)
        for col in colunas_alugados:
            largura = 60 if col == 'id' else 140
            self.tree_alugados.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_alugados.column(col, width=largura, anchor=tk.CENTER)
        self.tree_alugados.pack(fill='both', expand=True)

        linha4 = ttk.Frame(self.frame_dash_scroll)
        linha4.pack(fill='x', padx=12, pady=4)
        ultimos_clientes_frame = ttk.LabelFrame(linha4, text="Últimos clientes registados")
        ultimos_clientes_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)
        reservas_frame = ttk.LabelFrame(linha4, text="Reservas do mês e total financeiro", style="Reservas.TLabelframe")
        reservas_frame.pack(side=tk.LEFT, fill='both', expand=True, padx=6, pady=2)

        colunas_clientes = ('id', 'nome_completo', 'nif', 'telefone', 'email')
        self.tree_clientes_dashboard = ttk.Treeview(ultimos_clientes_frame, columns=colunas_clientes, show='headings',
                                                    height=6)
        for col in colunas_clientes:
            largura = 60 if col == 'id' else (200 if col == "email" else 160)
            self.tree_clientes_dashboard.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_clientes_dashboard.column(col, width=largura, anchor=tk.CENTER)
        self.tree_clientes_dashboard.pack(fill='both', expand=True)

        self.label_reservas_financeiro = ttk.Label(reservas_frame, text="", background="#fff8c6",
                                                   font=('Calibri', 12, 'bold'))
        self.label_reservas_financeiro.pack(fill="both", expand=True, padx=10, pady=12)

    # Função para o gráfico, que utiliza as bibliotecas Pandas e Matplotlib.
    def exibir_grafico_frota(self):
        veiculos = db.listar_veiculos()
        categorias = [v[6] for v in veiculos if v[6]]
        if not categorias:
            messagebox.showinfo("Gráfico", "Sem veículos registados para gerar gráfico.")
            return
        dados = pd.Series(categorias).value_counts()
        plt.figure(figsize=(8, 5))
        dados.plot(kind="bar", color="skyblue")
        plt.title("Quantidade de Veículos por Categoria")
        plt.xlabel("Categoria")
        plt.ylabel("Quantidade")
        plt.tight_layout()
        plt.show()

    # Constrói a interface da aba de gestão de Veículos.
    def criar_aba_veiculos(self):
        main_pane = ttk.PanedWindow(self.tab_veiculos, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.Frame(main_pane)
        main_pane.add(left_frame, weight=1)
        form_frame = ttk.LabelFrame(left_frame, text="Detalhes do Veículo")
        form_frame.pack(padx=10, pady=10, fill='x')
        form_frame.grid_columnconfigure(1, weight=1)

        fields = [
            ("Tipo", ["Carro", "Mota"]),
            ("Marca", None),
            ("Modelo", None),
            ("Ano", None),
            ("Placa", None),
            ("Categoria", ["Económico", "Silver", "Gold"]),
            ("Quantidade Pessoas", None),
            ("Imagem URL", None),
            ("Valor Diária", None),
            ("Data Última Revisão", "date"),
            ("Data Próxima Revisão", "date"),
            ("Data Última Legalização", "date"),
            ("Data Próxima Legalização", "date")
        ]
        self.veiculo_entries = {}
        row = 0
        for label, options in fields:
            ttk.Label(form_frame, text=label + ":").grid(row=row, column=0, padx=5, pady=7, sticky=tk.W)
            frm = ttk.Frame(form_frame)
            frm.grid(row=row, column=1, padx=5, pady=7, sticky=tk.EW)
            frm.grid_columnconfigure(0, weight=1)
            if options == "date":
                entry = DateEntry(frm, date_pattern='yyyy-mm-dd', width=26)
            elif isinstance(options, list):
                entry = ttk.Combobox(frm, values=options, state="readonly", width=24)
            else:
                entry = ttk.Entry(frm, width=28)
            entry.grid(row=0, column=0, sticky=tk.EW)
            key = label.lower().replace(" ", "_")
            self.veiculo_entries[key] = entry
            row += 1

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=(10, 2))
        ttk.Button(button_frame, text="Guardar", command=self.guardar_veiculo, width=14).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="Editar", command=self.editar_veiculo_selecionado, width=14).pack(side=tk.LEFT,
                                                                                                        padx=8)
        row += 1
        eliminar_frame = ttk.Frame(form_frame)
        eliminar_frame.grid(row=row, column=0, columnspan=2, pady=(2, 8))
        ttk.Button(eliminar_frame, text="Eliminar", command=self.eliminar_veiculo_selecionado, width=31).pack(padx=2)

        table_frame = ttk.LabelFrame(main_pane, text="Frota de Veículos", padding=0)
        main_pane.add(table_frame, weight=3)

        busca_frame = ttk.Frame(table_frame)
        busca_frame.pack(pady=6, fill='x')
        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_veiculo_entry = ttk.Entry(busca_frame, width=32)
        self.busca_veiculo_entry.pack(side=tk.LEFT, fill='x', expand=True)
        self.busca_veiculo_entry.bind("<Return>", self.buscar_veiculos)
        ttk.Button(busca_frame, text="Limpar", command=self.limpar_busca_veiculos).pack(side=tk.LEFT, padx=5)

        colunas = ('id', 'tipo', 'marca', 'modelo', 'ano', 'placa', 'categoria', 'status')
        self.tree_veiculos = ttk.Treeview(table_frame, columns=colunas, show="headings", height=15)
        for col in colunas:
            if col in ['id', 'ano', 'tipo']:
                largura = 80  # Um pouco mais que o ID para o texto não cortar
            else:
                largura = 125
            self.tree_veiculos.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_veiculos.column(col, width=largura, anchor=tk.CENTER)
        self.tree_veiculos.pack(fill=tk.BOTH, expand=True, side='top')

        action_buttons_frame = ttk.Frame(table_frame)
        action_buttons_frame.pack(pady=8, fill='x', side='bottom')
        action_buttons_frame.grid_columnconfigure(0, weight=1)
        action_buttons_frame.grid_columnconfigure(1, weight=1)
        action_buttons_frame.grid_columnconfigure(2, weight=1)
        ttk.Button(action_buttons_frame, text="Marcar Manutenção", command=lambda: self.marcar_manutencao(True),
                   width=20).grid(row=0, column=0, sticky='e', padx=10)
        ttk.Button(action_buttons_frame, text="Fim Manutenção", command=lambda: self.marcar_manutencao(False),
                   width=20).grid(row=0, column=1, sticky='', padx=10)
        ttk.Button(action_buttons_frame, text="Exportar Veículos", command=self.exportar_veiculos,
                   width=20).grid(row=0, column=2, sticky='w', padx=10)

    # Constrói a interface da aba de gestão de Clientes.
    def criar_aba_clientes(self):
        main_pane = ttk.PanedWindow(self.tab_clientes, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.Frame(main_pane)
        main_pane.add(left_frame, weight=0)
        form_frame = ttk.LabelFrame(left_frame, text="Detalhes do Cliente")
        form_frame.pack(padx=10, pady=10, fill='x')
        form_frame.grid_columnconfigure(1, weight=1)

        fields = {"Nome Completo:": None, "NIF:": None, "Telefone:": None, "Email:": None}
        self.cliente_entries = {}
        row = 0
        for label in fields:
            ttk.Label(form_frame, text=label).grid(row=row, column=0, padx=5, pady=5, sticky=tk.W)
            entry = ttk.Entry(form_frame, width=35)
            entry.grid(row=row, column=1, padx=5, pady=5, sticky=tk.EW)
            self.cliente_entries[label.replace(":", "")] = entry
            row += 1

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Guardar", command=self.guardar_cliente, width=20).pack(pady=5, fill='x')
        ttk.Button(button_frame, text="Editar", command=self.editar_cliente_selecionado, width=20).pack(pady=5,
                                                                                                        fill='x')
        ttk.Button(button_frame, text="Eliminar", command=self.eliminar_cliente_selecionado, width=20).pack(pady=5,
                                                                                                            fill='x')

        table_frame = ttk.LabelFrame(main_pane, text="Lista de Clientes", padding=0)
        main_pane.add(table_frame, weight=10)

        busca_frame = ttk.Frame(table_frame)
        busca_frame.pack(pady=5, fill='x')
        ttk.Label(busca_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.busca_cliente_entry = ttk.Entry(busca_frame)
        self.busca_cliente_entry.pack(side=tk.LEFT, fill='x', expand=True)
        self.busca_cliente_entry.bind("<Return>", self.buscar_clientes)
        ttk.Button(busca_frame, text="Limpar", command=self.limpar_busca_clientes).pack(side=tk.LEFT, padx=5)

        colunas = ('id', 'nome_completo', 'nif', 'telefone', 'email')
        self.tree_clientes = ttk.Treeview(table_frame, columns=colunas, show='headings', height=12)
        for col in colunas:
            largura = 60 if col == "id" else 160
            self.tree_clientes.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_clientes.column(col, width=largura, anchor=tk.CENTER)
        self.tree_clientes.pack(fill=tk.BOTH, expand=True, side='top')

        btn_export_clientes = ttk.Button(table_frame, text="Exportar Clientes", command=self.exportar_clientes,
                                         width=20)
        btn_export_clientes.pack(pady=8)

    # Constrói a interface da aba de gestão de Reservas.
    def criar_aba_reservas(self):
        main_pane = ttk.PanedWindow(self.tab_reservas, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.Frame(main_pane)
        main_pane.add(left_frame, weight=1)
        form_frame = ttk.LabelFrame(left_frame, text="Dados da Reserva")
        form_frame.pack(padx=10, pady=10, fill='x')
        form_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_cliente_combo = ttk.Combobox(form_frame, state="readonly", width=33)
        self.reserva_cliente_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)

        ttk.Label(form_frame, text="Veículo:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_veiculo_combo = ttk.Combobox(form_frame, state="readonly", width=33)
        self.reserva_veiculo_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        self.reserva_veiculo_combo.bind("<<ComboboxSelected>>", self._calcular_valor_reserva)

        ttk.Label(form_frame, text="Data Início:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_inicio_entry = DateEntry(form_frame, date_pattern='yyyy-mm-dd', width=31)
        self.reserva_inicio_entry.grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
        self.reserva_inicio_entry.bind("<<DateEntrySelected>>", self._calcular_valor_reserva)

        ttk.Label(form_frame, text="Data Fim:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_fim_entry = DateEntry(form_frame, date_pattern='yyyy-mm-dd', width=31)
        self.reserva_fim_entry.grid(row=3, column=1, padx=5, pady=5, sticky=tk.EW)
        self.reserva_fim_entry.bind("<<DateEntrySelected>>", self._calcular_valor_reserva)

        ttk.Label(form_frame, text="Valor Total (€):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_valor_entry = ttk.Entry(form_frame, width=35)
        self.reserva_valor_entry.grid(row=4, column=1, padx=5, pady=5, sticky=tk.EW)

        ttk.Label(form_frame, text="Forma de Pagamento:").grid(row=5, column=0, padx=5, pady=5, sticky=tk.W)
        self.reserva_pagamento_combo = ttk.Combobox(form_frame, values=["Cash", "Multibanco", "Transferencia"],
                                                    state="readonly", width=31)
        self.reserva_pagamento_combo.grid(row=5, column=1, padx=5, pady=5, sticky=tk.EW)

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Guardar", command=self.guardar_reserva, width=34).pack(pady=5, fill='x')
        ttk.Button(button_frame, text="Editar", command=self.editar_reserva_selecionada, width=34).pack(pady=5,
                                                                                                        fill='x')
        ttk.Button(button_frame, text="Cancelar Reserva", command=self.cancelar_reserva_selecionada, width=34).pack(
            pady=5, fill='x')

        table_frame = ttk.LabelFrame(main_pane, text="Reservas", padding=0)
        main_pane.add(table_frame, weight=3)

        colunas = ('id', 'cliente', 'marca', 'modelo', 'inicio', 'fim', 'valor', 'status')
        self.tree_reservas = ttk.Treeview(table_frame, columns=colunas, show='headings', height=12)
        for col in colunas:
            if col == "id" or col == "valor":
                largura = 60
            else:
                largura = 120
            self.tree_reservas.heading(col, text=col.replace('_', ' ').capitalize())
            self.tree_reservas.column(col, width=largura, anchor=tk.CENTER)
        self.tree_reservas.pack(fill=tk.BOTH, expand=True, side='top', padx=0, pady=0)

        btn_export_reservas = ttk.Button(table_frame, text="Exportar Reservas", command=self.exportar_reservas,
                                         width=21)
        btn_export_reservas.pack(pady=8)

    # --- Lógica da Aplicação ---

    def guardar_veiculo(self):
        valores = [entry.get() for entry in self.veiculo_entries.values()]
        if not all(valores[:6]):
            messagebox.showerror("Erro", "Todos os campos principais são obrigatórios.")
            return

        db.adicionar_veiculo(*valores)
        messagebox.showinfo("Sucesso", "Veículo guardado com sucesso.")
        self.atualizar_todas_tabelas()
        for entry in self.veiculo_entries.values():
            if hasattr(entry, 'set'):
                entry.set('')
            else:
                entry.delete(0, tk.END)

    def editar_veiculo_selecionado(self, event=None):
        selecionado = self.tree_veiculos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Por favor, selecione um veículo para editar.")
            return

        id_veiculo_selecionado = self.tree_veiculos.item(selecionado[0])['values'][0]
        veiculo_atual = db.buscar_veiculo_por_id(id_veiculo_selecionado)

        if not veiculo_atual:
            messagebox.showerror("Erro", "Não foi possível encontrar os dados completos do veículo.")
            return

        janela_edicao = tk.Toplevel(self.root)
        janela_edicao.title("Editar Veículo")
        frame_edicao = ttk.LabelFrame(janela_edicao, text="Alterar Dados")
        frame_edicao.pack(padx=10, pady=10)
        frame_edicao.grid_columnconfigure(1, weight=1)

        labels = [
            ("Tipo:", "tipo", ["Carro", "Mota"], veiculo_atual[1]),
            ("Marca:", "marca", None, veiculo_atual[2]),
            ("Modelo:", "modelo", None, veiculo_atual[3]),
            ("Ano:", "ano", None, veiculo_atual[4]),
            ("Placa:", "placa", None, veiculo_atual[5]),
            ("Categoria:", "categoria", ["Económico", "Silver", "Gold"], veiculo_atual[6]),
            ("Quantidade Pessoas:", "quantidade_pessoas", None, veiculo_atual[12]),
            ("Imagem URL:", "imagem_url", None, veiculo_atual[13]),
            ("Valor Diária:", "valor_diaria", None, veiculo_atual[14]),
            ("Data Última Revisão:", "data_ultima_revisao", "date", veiculo_atual[8]),
            ("Data Próxima Revisão:", "data_proxima_revisao", "date", veiculo_atual[9]),
            ("Data Última Legalização:", "data_ultima_legalizacao", "date", veiculo_atual[10]),
            ("Data Próxima Legalização:", "data_proxima_legalizacao", "date", veiculo_atual[11])
        ]
        entries_edicao = {}
        row = 0
        for ui_label, code_key, option, value in labels:
            ttk.Label(frame_edicao, text=ui_label).grid(row=row, column=0, padx=5, pady=5, sticky=tk.W)

            frm = ttk.Frame(frame_edicao)
            frm.grid(row=row, column=1, padx=5, pady=3, sticky=tk.EW)
            frm.grid_columnconfigure(0, weight=1)

            entry = None
            if option == "date":
                entry = DateEntry(frm, date_pattern='yyyy-mm-dd', width=18)
                if value:
                    entry.set_date(value)
            elif isinstance(option, list):
                entry = ttk.Combobox(frm, values=option, state="readonly", width=16)
                if value:
                    entry.set(value)
            else:
                entry = ttk.Entry(frm, width=20)
                if value is not None:
                    entry.insert(0, str(value))

            entry.grid(row=0, column=0, sticky=tk.EW)
            entries_edicao[code_key] = entry
            row += 1

        def salvar():
            novos_valores = [
                entries_edicao['tipo'].get(),
                entries_edicao['marca'].get(),
                entries_edicao['modelo'].get(),
                entries_edicao['ano'].get(),
                entries_edicao['placa'].get(),
                entries_edicao['categoria'].get(),
                entries_edicao['quantidade_pessoas'].get(),
                entries_edicao['imagem_url'].get(),
                entries_edicao['valor_diaria'].get(),
                entries_edicao['data_ultima_revisao'].get(),
                entries_edicao['data_proxima_revisao'].get(),
                entries_edicao['data_ultima_legalizacao'].get(),
                entries_edicao['data_proxima_legalizacao'].get()
            ]

            if not all(str(v).strip() for v in novos_valores[:6]):
                messagebox.showerror("Erro", "Os campos principais são obrigatórios.", parent=janela_edicao)
                return

            db.atualizar_veiculo(id_veiculo_selecionado,
                                 novos_valores[0], novos_valores[1], novos_valores[2], novos_valores[3],
                                 novos_valores[4], novos_valores[5], novos_valores[6], novos_valores[7],
                                 novos_valores[8], novos_valores[9], novos_valores[10], novos_valores[11],
                                 novos_valores[12])
            janela_edicao.destroy()
            messagebox.showinfo("Sucesso", "Veículo atualizado.")
            self.atualizar_todas_tabelas()

        ttk.Button(frame_edicao, text="Salvar Alterações", command=salvar).grid(row=row, columnspan=2, pady=10)

    def eliminar_veiculo_selecionado(self):
        selecionado = self.tree_veiculos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um veículo para eliminar.")
            return
        id_veiculo = self.tree_veiculos.item(selecionado[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"Tem a certeza que deseja eliminar o veículo ID {id_veiculo}?"):
            db.eliminar_veiculo(id_veiculo)
            messagebox.showinfo("Sucesso", "Veículo eliminado.")
            self.atualizar_todas_tabelas()

    def marcar_manutencao(self, iniciar):
        selecionado = self.tree_veiculos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um veículo.")
            return
        id_veiculo = self.tree_veiculos.item(selecionado[0])['values'][0]
        # Aqui, a list comprehension é uma forma concisa de encontrar o veículo na lista já carregada.
        veiculo_completo = next((v for v in db.listar_veiculos() if v[0] == id_veiculo), None)
        if not veiculo_completo: return

        status_atual = veiculo_completo[7]
        if iniciar:
            if status_atual != "Disponível":
                messagebox.showwarning("Aviso",
                                       f"Só pode colocar em manutenção veículos 'Disponíveis'. Status atual: {status_atual}")
                return
            novo_status = "Em Manutenção"
        else:
            if status_atual != "Em Manutenção":
                messagebox.showinfo("Info", "O veículo não está em manutenção.")
                return
            novo_status = "Disponível"
        db.atualizar_status_veiculo(id_veiculo, novo_status)
        messagebox.showinfo("Sucesso", f"Status do veículo ID {id_veiculo} alterado para '{novo_status}'.")
        self.atualizar_todas_tabelas()

    def buscar_veiculos(self, event=None):
        termo = self.busca_veiculo_entry.get()
        # Limpa a visualização atual da tabela antes de mostrar os resultados da busca.
        for item in self.tree_veiculos.get_children():
            self.tree_veiculos.delete(item)
        # Insere apenas os veículos que correspondem ao termo da busca.
        for veiculo in db.buscar_veiculos_por_termo(termo):
            self.tree_veiculos.insert('', tk.END, values=veiculo[:8])

    def limpar_busca_veiculos(self):
        self.busca_veiculo_entry.delete(0, tk.END)
        self.atualizar_todas_tabelas()

    def guardar_cliente(self):
        valores = [entry.get() for entry in self.cliente_entries.values()]
        if not all(valores[:2]):
            messagebox.showerror("Erro", "Nome e NIF são obrigatórios.")
            return
        db.adicionar_cliente(*valores)
        messagebox.showinfo("Sucesso", "Cliente guardado.")
        self.atualizar_todas_tabelas()
        for entry in self.cliente_entries.values():
            entry.delete(0, tk.END)

    def editar_cliente_selecionado(self, event=None):
        selecionado = self.tree_clientes.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Por favor, selecione um cliente para editar.")
            return
        id_cliente = self.tree_clientes.item(selecionado[0])['values'][0]
        cliente_atual = db.buscar_cliente_por_id(id_cliente)
        if not cliente_atual:
            return

        janela_edicao = tk.Toplevel(self.root)
        janela_edicao.title("Editar Cliente")
        frame_edicao = ttk.LabelFrame(janela_edicao, text="Alterar Dados")
        frame_edicao.pack(padx=10, pady=10)
        fields = {"Nome Completo:": cliente_atual[1], "NIF:": cliente_atual[2], "Telefone:": cliente_atual[3],
                  "Email:": cliente_atual[4]}
        entries_edicao = {}
        row = 0
        for label, value in fields.items():
            ttk.Label(frame_edicao, text=label).grid(row=row, column=0, padx=5, pady=5)
            entry = ttk.Entry(frame_edicao, width=30)
            entry.insert(0, value)
            entry.grid(row=row, column=1, padx=5, pady=5)
            entries_edicao[label.replace(':', '')] = entry
            row += 1

        def salvar():
            novos_valores = [entry.get() for entry in entries_edicao.values()]
            db.atualizar_cliente(id_cliente, *novos_valores)
            janela_edicao.destroy()
            messagebox.showinfo("Sucesso", "Cliente atualizado.")
            self.atualizar_todas_tabelas()

        ttk.Button(frame_edicao, text="Salvar Alterações", command=salvar).grid(row=row, columnspan=2, pady=10)

    def eliminar_cliente_selecionado(self):
        selecionado = self.tree_clientes.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente para eliminar.")
            return
        id_cliente = self.tree_clientes.item(selecionado[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"Tem a certeza que deseja eliminar o cliente ID {id_cliente}?"):
            db.eliminar_cliente(id_cliente)
            messagebox.showinfo("Sucesso", "Cliente eliminado.")
            self.atualizar_todas_tabelas()

    def buscar_clientes(self, event=None):
        termo = self.busca_cliente_entry.get()
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)
        for cliente in db.buscar_clientes_por_termo(termo):
            self.tree_clientes.insert('', tk.END, values=cliente)

    def limpar_busca_clientes(self):
        self.busca_cliente_entry.delete(0, tk.END)
        self.atualizar_todas_tabelas()

    def guardar_reserva(self):
        try:
            id_cliente = self.cliente_map[self.reserva_cliente_combo.get()]
            id_veiculo = self.veiculo_map[self.reserva_veiculo_combo.get()]
            data_inicio = self.reserva_inicio_entry.get()
            data_fim = self.reserva_fim_entry.get()
            valor = self.reserva_valor_entry.get()
            pagamento = self.reserva_pagamento_combo.get()

            if not all([id_cliente, id_veiculo, data_inicio, data_fim, valor, pagamento]):
                messagebox.showerror("Erro", "Todos os campos da reserva são obrigatórios.")
                return

            db.adicionar_reserva(id_cliente, id_veiculo, data_inicio, data_fim, valor, pagamento)
            messagebox.showinfo("Sucesso", "Reserva criada.")
            self.atualizar_todas_tabelas()
        except KeyError:
            messagebox.showerror("Erro", "Por favor, selecione um cliente e um veículo válidos.")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def _calcular_valor_reserva(self, event=None):
        try:
            data_inicio_str = self.reserva_inicio_entry.get()
            data_fim_str = self.reserva_fim_entry.get()

            veiculo_selecionado = self.reserva_veiculo_combo.get()
            if not data_inicio_str or not data_fim_str or not veiculo_selecionado:
                return

            id_veiculo = self.veiculo_map[veiculo_selecionado]
            veiculo = db.buscar_veiculo_por_id(id_veiculo)
            valor_diaria = veiculo[14]

            if valor_diaria is None or valor_diaria <= 0:
                self.reserva_valor_entry.delete(0, tk.END)
                return

            data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
            data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
            dias = (data_fim - data_inicio).days

            dias = dias if dias >= 1 else 1

            valor_total = dias * valor_diaria
            self.reserva_valor_entry.delete(0, tk.END)
            self.reserva_valor_entry.insert(0, f"{valor_total:.2f}")

        except (ValueError, KeyError):
            self.reserva_valor_entry.delete(0, tk.END)

    def cancelar_reserva_selecionada(self):
        selecionado = self.tree_reservas.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione uma reserva para cancelar.")
            return

        dados_reserva = self.tree_reservas.item(selecionado[0])['values']
        id_reserva = dados_reserva[0]

        # Para obter o id_veiculo, precisamos de uma consulta mais completa.
        reserva_completa = db.listar_reservas_detalhadas()
        id_veiculo = next((r[8] for r in reserva_completa if r[0] == id_reserva), None)

        if not id_veiculo:
            messagebox.showerror("Erro", "Não foi possível encontrar o veículo associado a esta reserva.")
            return

        if messagebox.askyesno("Confirmar",
                               f"Tem a certeza que deseja cancelar a reserva ID {id_reserva}?"):
            db.cancelar_reserva(id_reserva, id_veiculo)
            messagebox.showinfo("Sucesso", "Reserva cancelada e veículo marcado como 'Disponível'.")
            self.atualizar_todas_tabelas()

    def editar_reserva_selecionada(self):
        selecionado = self.tree_reservas.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione uma reserva para editar.")
            return

        id_reserva = self.tree_reservas.item(selecionado[0])['values'][0]
        reserva_atual = db.buscar_reserva_por_id(id_reserva)
        if not reserva_atual:
            messagebox.showerror("Erro", "Reserva não encontrada.")
            return

        janela_edicao = tk.Toplevel(self.root)
        janela_edicao.title("Editar Reserva")
        frame_edicao = ttk.LabelFrame(janela_edicao, text="Alterar Dados da Reserva")
        frame_edicao.pack(padx=10, pady=10)
        frame_edicao.grid_columnconfigure(1, weight=1)

        clientes = db.listar_clientes()
        cliente_map = {f"ID {c[0]}: {c[1]} (NIF: {c[2]})": c[0] for c in clientes}
        cliente_combo = ttk.Combobox(frame_edicao, values=list(cliente_map.keys()), state="readonly", width=35)
        cliente_selecionado_str = next((s for s, i in cliente_map.items() if i == reserva_atual[1]), None)
        if cliente_selecionado_str:
            cliente_combo.set(cliente_selecionado_str)
        cliente_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Label(frame_edicao, text="Cliente:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        veiculos = db.listar_veiculos()
        veiculo_map = {f"ID {v[0]}: {v[2]} {v[3]} ({v[5]})": v[0] for v in veiculos}
        veiculo_combo = ttk.Combobox(frame_edicao, values=list(veiculo_map.keys()), state="readonly", width=35)
        veiculo_selecionado_str = next((s for s, i in veiculo_map.items() if i == reserva_atual[2]), None)
        if veiculo_selecionado_str:
            veiculo_combo.set(veiculo_selecionado_str)
        veiculo_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Label(frame_edicao, text="Veículo:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)

        ttk.Label(frame_edicao, text="Data Início:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        entry_inicio = DateEntry(frame_edicao, date_pattern='yyyy-mm-dd')
        entry_inicio.set_date(reserva_atual[3])
        entry_inicio.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(frame_edicao, text="Data Fim:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        entry_fim = DateEntry(frame_edicao, date_pattern='yyyy-mm-dd')
        entry_fim.set_date(reserva_atual[4])
        entry_fim.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(frame_edicao, text="Valor Total (€):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        entry_valor = ttk.Entry(frame_edicao)
        entry_valor.insert(0, reserva_atual[5])
        entry_valor.grid(row=4, column=1, padx=5, pady=5)

        ttk.Label(frame_edicao, text="Status:").grid(row=5, column=0, padx=5, pady=5, sticky=tk.W)
        entry_status = ttk.Combobox(frame_edicao, values=["Ativa", "Concluída", "Cancelada"], state="readonly")
        entry_status.set(reserva_atual[6])
        entry_status.grid(row=5, column=1, padx=5, pady=5)

        ttk.Label(frame_edicao, text="Forma de Pagamento:").grid(row=6, column=0, padx=5, pady=5, sticky=tk.W)
        entry_pagamento = ttk.Combobox(frame_edicao, values=["Cash", "Multibanco", "Transferencia"], state="readonly")
        entry_pagamento.set(reserva_atual[7])
        entry_pagamento.grid(row=6, column=1, padx=5, pady=5)

        def salvar():
            try:
                id_cliente = cliente_map[cliente_combo.get()]
                id_veiculo = veiculo_map[veiculo_combo.get()]
                data_inicio = entry_inicio.get()
                data_fim = entry_fim.get()
                valor = entry_valor.get()
                status = entry_status.get()
                pagamento = entry_pagamento.get()
                db.atualizar_reserva(id_reserva, id_cliente, id_veiculo, data_inicio, data_fim, valor, status,
                                     pagamento)
                janela_edicao.destroy()
                messagebox.showinfo("Sucesso", "Reserva atualizada.")
                self.atualizar_todas_tabelas()
            except KeyError:
                messagebox.showerror("Erro", "Cliente ou Veículo inválido.", parent=janela_edicao)

        ttk.Button(frame_edicao, text="Salvar Alterações", command=salvar).grid(row=7, columnspan=2, pady=10)

    # --- Funções de Exportação ---

    def exportar_veiculos(self):
        veiculos = db.listar_veiculos()
        if not veiculos:
            messagebox.showinfo("Exportação", "Não há dados de veículos para exportar.")
            return

        colunas_export = [
            "id", "tipo", "marca", "modelo", "ano", "placa", "categoria", "status",
            "data_ultima_revisao", "data_proxima_revisao", "data_ultima_legalizacao",
            "data_proxima_legalizacao", "quantidade_pessoas", "imagem_url", "valor_diaria"
        ]

        df = pd.DataFrame(veiculos, columns=colunas_export)
        self._exportar_df("veiculos", df)

    def exportar_clientes(self):
        clientes = db.listar_clientes()
        if not clientes:
            messagebox.showinfo("Exportação", "Não há dados de clientes para exportar.")
            return
        df = pd.DataFrame(clientes, columns=["id", "nome_completo", "nif", "telefone", "email"])
        self._exportar_df("clientes", df)

    def exportar_reservas(self):
        reservas = db.listar_reservas_detalhadas()
        if not reservas:
            messagebox.showinfo("Exportação", "Não há dados de reservas para exportar.")
            return
        df = pd.DataFrame(reservas,
                          columns=["id", "cliente", "marca", "modelo", "inicio", "fim", "valor", "status", "id_veiculo",
                                   "forma_pagamento"])
        self._exportar_df("reservas", df)

    # Função centralizada e inteligente para exportar dados para diferentes formatos.
    def _exportar_df(self, nome, df):
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx"), ("CSV", "*.csv"), ("PDF", "*.pdf")],
            title=f"Exportar {nome}"
        )
        if not filename:
            return
        ext = os.path.splitext(filename)[1].lower()
        try:
            if ext == ".xlsx":
                df.to_excel(filename, index=False)
                messagebox.showinfo("Exportação", f"{nome.capitalize()} exportados para Excel!")
            elif ext == ".csv":
                df.to_csv(filename, index=False)
                messagebox.showinfo("Exportação", f"{nome.capitalize()} exportados para CSV!")
            elif ext == ".pdf":
                df_para_imprimir = df.copy()

                if nome == "veiculos":
                    colunas_pdf = ['id', 'tipo', 'marca', 'modelo', 'ano', 'placa', 'categoria', 'status',
                                   'valor_diaria']
                    df_para_imprimir = df_para_imprimir[colunas_pdf]

                orientation = 'L' if len(df_para_imprimir.columns) > 8 else 'P'
                pdf = FPDF(orientation)
                pdf.add_page()
                pdf.set_font("Arial", size=8)

                page_width = pdf.w - 2 * pdf.l_margin
                col_width = page_width / len(df_para_imprimir.columns)
                row_height = pdf.font_size * 1.5

                for col in df_para_imprimir.columns:
                    pdf.cell(col_width, row_height, str(col).replace('_', ' ').title(), border=1, align='C')
                pdf.ln(row_height)

                for _, row in df_para_imprimir.iterrows():
                    for item in row:
                        pdf.cell(col_width, row_height, str(item), border=1)
                    pdf.ln(row_height)

                pdf.output(filename)
                messagebox.showinfo("Exportação", f"{nome.capitalize()} exportados para PDF!")
            else:
                messagebox.showerror("Exportação", "Formato de arquivo não suportado.")
        except Exception as e:
            messagebox.showerror(f"Erro ao exportar para {ext.upper()}", f"Ocorreu um erro: {e}")

    # Esta função é o motor que mantém a interface sempre sincronizada com a base de dados.
    def atualizar_todas_tabelas(self):
        for tree in [self.tree_veiculos, self.tree_clientes, self.tree_reservas, self.tree_alertas_revisao,
                     self.tree_alertas_legalizacao, self.tree_alugados, self.tree_clientes_dashboard, self.tree_quant]:
            for item in tree.get_children():
                tree.delete(item)

        veiculos_lista = db.listar_veiculos()
        clientes_lista = db.listar_clientes()
        reservas_lista = db.listar_reservas_detalhadas()
        alertas_revisao = db.listar_veiculos_para_alerta(5, 'data_proxima_revisao')
        alertas_legalizacao = db.listar_veiculos_para_alerta(15, 'data_proxima_legalizacao')
        alugados_lista = db.listar_veiculos_alugados()
        ultimos_clientes = db.ultimos_clientes_registados()
        quant_veiculos = db.contagem_veiculos_por_tipo_categoria()
        n_res, total_financeiro = db.reservas_mes_financeiro()

        if veiculos_lista:
            for veiculo in veiculos_lista:
                self.tree_veiculos.insert('', tk.END, values=veiculo[:8])
        if clientes_lista:
            for cliente in clientes_lista:
                self.tree_clientes.insert('', tk.END, values=cliente)
        if reservas_lista:
            for reserva in reservas_lista:
                self.tree_reservas.insert('', tk.END, values=reserva[:8])
        if alertas_revisao:
            for alerta in alertas_revisao:
                self.tree_alertas_revisao.insert('', tk.END, values=alerta)
        if alertas_legalizacao:
            for alerta in alertas_legalizacao:
                self.tree_alertas_legalizacao.insert('', tk.END, values=alerta)
        if alugados_lista:
            for alugado in alugados_lista:
                try:
                    dias_restantes = int(float(alugado[4]))
                except (ValueError, TypeError):
                    dias_restantes = 0
                values = alugado[:4] + (dias_restantes,)
                self.tree_alugados.insert('', tk.END, values=values)
        if ultimos_clientes:
            for cliente in ultimos_clientes:
                self.tree_clientes_dashboard.insert('', tk.END, values=cliente)
        if quant_veiculos:
            for q in quant_veiculos:
                self.tree_quant.insert('', tk.END, values=q)

        self.label_reservas_financeiro[
            'text'] = f'Reservas do mês: {n_res} | Total financeiro: € {total_financeiro:.2f}'

        veiculos_disponiveis = [v for v in veiculos_lista if v[7] == 'Disponível']
        self.veiculo_map = {f"ID {v[0]}: {v[2]} {v[3]} ({v[5]})": v[0] for v in veiculos_disponiveis}
        self.reserva_veiculo_combo['values'] = list(self.veiculo_map.keys())
        self.cliente_map = {f"ID {c[0]}: {c[1]} (NIF: {c[2]})": c[0] for c in clientes_lista}
        self.reserva_cliente_combo['values'] = list(self.cliente_map.keys())

        num_veiculos = db.contar_registos('veiculos')
        num_clientes = db.contar_registos('clientes')
        minimo_necessario = num_clientes + 5
        if num_veiculos < minimo_necessario:
            faltam = minimo_necessario - num_veiculos
            self.alerta_stock_label['text'] = (
                f"Atenção: A frota ({num_veiculos} veículos) é insuficiente para a base de clientes ({num_clientes}). "
                f"Recomenda-se a aquisição de mais {faltam} veículo(s)."
            )
        else:
            self.alerta_stock_label['text'] = "Nível de stock da frota adequado."


# --- Ponto de Entrada e Lógica de Arranque da Aplicação ---
def main():
    root = tk.Tk()
    root.title("Login - Luxury Wheels")
    root.geometry("350x180")  # Tamanho inicial para a janela de login

    # Frame que vai conter os widgets de login
    login_frame = ttk.Frame(root, padding="20")
    login_frame.pack(expand=True, fill="both")

    # Função chamada quando o login é bem-sucedido
    def on_login_success(nome_utilizador):
        # 1. Apagamos o frame de login
        login_frame.destroy()

        # 2. Redimensionamos a janela para o tamanho da aplicação principal
        root.geometry("1280x720")

        # 3. Criamos a aplicação principal dentro da mesma janela 'root'
        app = AppGestaoFrota(root)
        root.title(f"Luxury Wheels - Gestão de Frota (Utilizador: {nome_utilizador})")

    # Função para verificar as credenciais
    def tentar_login():
        username = user_entry.get()
        password = pass_entry.get()
        utilizador = db.verificar_login(username, password)
        if utilizador:
            on_login_success(utilizador[0])
        else:
            messagebox.showerror("Erro de Login", "Utilizador ou password incorretos.")

    # Widgets do formulário de login
    ttk.Label(login_frame, text="Utilizador:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
    user_entry = ttk.Entry(login_frame, width=25)
    user_entry.grid(row=0, column=1, sticky=tk.E, padx=5)

    ttk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
    pass_entry = ttk.Entry(login_frame, show="*", width=25)
    pass_entry.grid(row=1, column=1, sticky=tk.E, padx=5)
    pass_entry.bind("<Return>", lambda event: tentar_login())

    login_button = ttk.Button(login_frame, text="Login", command=tentar_login)
    login_button.grid(row=2, columnspan=2, pady=20)

    root.mainloop()


if __name__ == '__main__':
    main()
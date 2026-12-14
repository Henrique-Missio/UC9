"""Janela de itens do kit (A11). Não sabe SQL: recebe as funções que buscam os dados."""
from tkinter import ttk

import customtkinter as ctk

TITULO = 'Kits de manutenção'


class JanelaItens(ctk.CTk):
    """listar_kits() devolve [(id, nome)]; listar_itens(kit_id) devolve [(id, nome, quantidade)]."""

    def __init__(self, listar_kits, listar_itens):
        # O padrão é 'system', que segue o Windows; a lista (ttk) não acompanha o modo escuro.
        ctk.set_appearance_mode('light')
        super().__init__()
        self._listar_itens = listar_itens
        self._kits = {f'{nome} (kit {kit_id})': kit_id for kit_id, nome in listar_kits()}
        self.title(TITULO)
        self.geometry('760x460')
        # 1. Organize a janela em grade: linha 0 (topo, nas duas colunas), linha 1 (lista à esquerda,
        #    formulário à direita), linha 2 (status, nas duas colunas). Só a lista cresce com a janela.
        
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        
        # 2. Topo: rótulo Kit e self.kit, um CTkComboBox só de escolha com os rótulos de self._kits,
        #    que chama self.mostrar quando a escolha muda.
        
        topo = ctk.CTkFrame(self)
        topo.grid(row=0, column=0, columnspan=2, padx=16, pady=(14, 8), sticky='ew')

        ctk.CTkLabel(topo, text='Kit').pack(side='left', padx=(14, 8), pady=10)
        rotulos = list(self._kits.keys())
        self.kit = ctk.CTkComboBox(topo, values=rotulos, state='readonly', width=260, command=self.mostrar,)
        self.kit.pack(side='left', padx=(0, 14), pady=10)
        
        # 3. Lista: self.lista, um ttk.Treeview com as colunas Item e Quantidade e uma barra de rolagem.
        
        quadro_lista = ctk.CTkFrame(self)
        quadro_lista.grid(row=1, column=0, padx=(16, 8), pady=8, sticky='nsew')
        quadro_lista.grid_rowconfigure(0, weight=1)
        quadro_lista.grid_columnconfigure(0, weight=1)
        quadro_lista.grid_columnconfigure(1, weight=0)

        self.lista = ttk.Treeview(quadro_lista, columns=('Item', 'Quantidade'), show='headings',)
        self.lista.heading('Item', text='Item', anchor='w')
        self.lista.heading('Quantidade', text='Quantidade', anchor='e')
        self.lista.column('Item', anchor='w', stretch=True)
        self.lista.column('Quantidade', width=140, anchor='e', stretch=False)

        barra_rolagem = ttk.Scrollbar(quadro_lista, orient='vertical', command=self.lista.yview,)
        self.lista.configure(yscrollcommand=barra_rolagem.set)

        self.lista.grid(row=0, column=0, padx=(10, 0), pady=10, sticky='nsew')
        barra_rolagem.grid(row=0, column=1, padx=(0, 8), pady=10, sticky='ns')
        
        # 4. Formulário: Nome (self.nome), Quantidade (self.quantidade) e o botão self.adicionar,
        #    desligado até a A12.
        
        formulario = ctk.CTkFrame(self, width=230)
        formulario.grid(row=1, column=1, padx=(8, 16), pady=8, sticky='ns')
        formulario.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(formulario, text='Novo item', font=ctk.CTkFont(weight='bold'),).grid(row=0, column=0, padx=14, pady=(14, 8), sticky='w')

        ctk.CTkLabel(formulario, text='Nome').grid(row=1, column=0, padx=14, pady=(4, 2), sticky='w')
        self.nome = ctk.CTkEntry(formulario, placeholder_text='Ex.: Alicate')
        self.nome.grid(row=2, column=0, padx=14, pady=(0, 10), sticky='ew')

        ctk.CTkLabel(formulario, text='Quantidade').grid(row=3, column=0, padx=14, pady=(4, 2), sticky='w')
        self.quantidade = ctk.CTkEntry(formulario, placeholder_text='Inteiro maior que zero')
        self.quantidade.grid(row=4, column=0, padx=14, pady=(0, 14), sticky='ew')

        self.adicionar = ctk.CTkButton(formulario, text='Adicionar', state='disabled',)
        self.adicionar.grid(row=5, column=0, padx=14, pady=(0, 14), sticky='ew')
        
        # 5. Status: self.status, um CTkLabel. Sem kits, ele diz Nenhum kit cadastrado. e a lista fica vazia;
        #    com kits, a janela abre no primeiro e mostra os itens dele.
        self.status = ctk.CTkLabel(self, text='Nenhum kit cadastrado.')
        self.status.grid(row=2, column=0, columnspan=2, padx=16, pady=(4, 12), sticky='w')

        if rotulos:
            self.kit.set(rotulos[0])
            self.mostrar(rotulos[0])
        else:
            self.kit.set('')
            self.mostrar()

    def kit_atual(self):
        return self._kits.get(self.kit.get())

    def mostrar(self, _escolha=None):
        """Troca o conteúdo da lista pelos itens do kit escolhido e atualiza o status."""
        # Cada linha da lista usa o id do item como iid. Status: '2 itens · 5 unidades' ou '1 item · 5 unidades'.
        for item_id in self.lista.get_children():
            self.lista.delete(item_id)

        kit_id = self.kit_atual()
        if kit_id is None:
            self.status.configure(text='Nenhum kit cadastrado.')
            return

        itens = self._listar_itens(kit_id)
        total_unidades = 0
        for item_id, nome, quantidade in itens:
            self.lista.insert('', 'end', iid=str(item_id), values=(nome, quantidade))
            total_unidades += quantidade

        qtd_itens = len(itens)
        palavra_item = 'item' if qtd_itens == 1 else 'itens'
        palavra_unidade = 'unidade' if total_unidades == 1 else 'unidades'
        self.status.configure(text=f'{qtd_itens} {palavra_item} · {total_unidades} {palavra_unidade}')

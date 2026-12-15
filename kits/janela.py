"""Janela de itens do kit (A12). Não sabe SQL: recebe funções e valida com o domínio."""
from tkinter import ttk
import customtkinter as ctk

from kits.modelo import ItemKit
from kits.regras import QuantidadeInvalida, ler_quantidade

VERMELHO = '#c62828'
VERDE = '#2e7d32'

TITULO = 'Kits de manutenção'


class JanelaItens(ctk.CTk):
    """listar_kits() devolve [(id, nome)]; listar_itens(kit_id) devolve [(id, nome, quantidade)];
    adicionar(kit_id, item) recebe um ItemKit já validado e pode recusar com LookupError ou ValueError."""

    def __init__(self, listar_kits, listar_itens, adicionar):
        ctk.set_appearance_mode('light')
        super().__init__()
        self._listar_itens = listar_itens
        self._adicionar = adicionar
        self._kits = {f'{nome} (kit {kit_id})': kit_id for kit_id, nome in listar_kits()}
        self.title(TITULO)
        self.geometry('760x460')

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        topo = ctk.CTkFrame(self)
        topo.grid(row=0, column=0, columnspan=2,padx=16, pady=(14, 8), sticky='ew')

        ctk.CTkLabel(topo, text='Kit').pack(side='left', padx=(14, 8), pady=10)
        rotulos = list(self._kits.keys())
        self.kit = ctk.CTkComboBox(topo, values=rotulos, state='readonly', width=260, command=lambda _escolha: self.mostrar(),)
        self.kit.pack(side='left', padx=(0, 14), pady=10)

        quadro_lista = ctk.CTkFrame(self)
        quadro_lista.grid(row=1, column=0, padx=(16, 8), pady=8, sticky='nsew')
        quadro_lista.grid_rowconfigure(0, weight=1)
        quadro_lista.grid_columnconfigure(0, weight=1)
        quadro_lista.grid_columnconfigure(1, weight=0)

        self.lista = ttk.Treeview(quadro_lista, columns=('Item', 'Quantidade'), show='headings')
        self.lista.heading('Item', text='Item', anchor='w')
        self.lista.heading('Quantidade', text='Quantidade', anchor='e')
        self.lista.column('Item', anchor='w', stretch=True)
        self.lista.column('Quantidade', width=140, anchor='e', stretch=False)

        barra_rolagem = ttk.Scrollbar(quadro_lista, orient='vertical', command=self.lista.yview)
        self.lista.configure(yscrollcommand=barra_rolagem.set)

        self.lista.grid(row=0, column=0, padx=(10, 0), pady=10, sticky='nsew')
        barra_rolagem.grid(row=0, column=1, padx=(0, 8), pady=10, sticky='ns')

        self._formulario = ctk.CTkFrame(self, width=230)
        self._formulario.grid(row=1, column=1, padx=(8, 16), pady=8, sticky='ns')
        self._formulario.grid_columnconfigure(0, weight=1)
        self._montar_formulario()

        self.status = ctk.CTkLabel(self, text='Nenhum kit cadastrado.')
        self.status.grid(row=2, column=0, columnspan=2, padx=16, pady=(4, 12), sticky='w')

        if rotulos:
            self.kit.set(rotulos[0])
            self.mostrar()
        else:
            self.kit.set('')
            self.adicionar.configure(state='disabled')
            self.mostrar()

    def _montar_formulario(self):
        formulario = self._formulario

        ctk.CTkLabel(formulario, text='Novo item', font=ctk.CTkFont(weight='bold')).grid(row=0, column=0, padx=14, pady=(14, 8), sticky='w')

        ctk.CTkLabel(formulario, text='Nome').grid(row=1, column=0, padx=14, pady=(4, 2), sticky='w')
        self.nome = ctk.CTkEntry(formulario, placeholder_text='Ex.: Alicate')
        self.nome.grid(row=2, column=0, padx=14, pady=(0, 2), sticky='ew')
        self._borda_padrao = self.nome.cget('border_color')

        self.erro_nome = ctk.CTkLabel(formulario, text='', text_color=VERMELHO, wraplength=200, justify='left')
        self.erro_nome.grid(row=3, column=0, padx=14, pady=(0, 6), sticky='w')

        ctk.CTkLabel(formulario, text='Quantidade').grid(row=4, column=0, padx=14, pady=(4, 2), sticky='w')
        self.quantidade = ctk.CTkEntry(formulario, placeholder_text='Inteiro maior que zero')
        self.quantidade.grid(row=5, column=0, padx=14,pady=(0, 2), sticky='ew')

        self.erro_quantidade = ctk.CTkLabel(formulario, text='', text_color=VERMELHO, wraplength=200, justify='left')
        self.erro_quantidade.grid(row=6, column=0, padx=14, pady=(0, 8), sticky='w')

        self.adicionar = ctk.CTkButton(formulario, text='Adicionar', command=self.confirmar)
        self.adicionar.grid(row=7, column=0, padx=14, pady=(0, 6), sticky='ew')

        self.aviso = ctk.CTkLabel(formulario, text='', wraplength=200, justify='left')
        self.aviso.grid(row=8, column=0, padx=14, pady=(2, 14), sticky='w')

        def confirmar_enter(_evento):
            self.confirmar()
            return 'break'

        def limpar_erro_nome(evento):
            if evento.keysym in ('Return', 'KP_Enter'):
                return
            self.erro_nome.configure(text='')
            self.nome.configure(border_color=self._borda_padrao)
            self.aviso.configure(text='')

        def limpar_erro_quantidade(evento):
            if evento.keysym in ('Return', 'KP_Enter'):
                return
            self.erro_quantidade.configure(text='')
            self.quantidade.configure(border_color=self._borda_padrao)
            self.aviso.configure(text='')

        for campo in (self.nome, self.quantidade):
            campo.bind('<Return>', confirmar_enter)
            campo.bind('<KP_Enter>', confirmar_enter)

        self.nome.bind('<KeyRelease>', limpar_erro_nome)
        self.quantidade.bind('<KeyRelease>', limpar_erro_quantidade)
        
    def kit_atual(self):
        return self._kits.get(self.kit.get())

    def mostrar(self, _escolha=None):
        """Troca o conteúdo da lista pelos itens do kit escolhido e atualiza o status."""
        self.lista.delete(*self.lista.get_children())
        kit_id = self._kits.get(self.kit.get())

        if kit_id is None:
            self.status.configure(text='Nenhum kit cadastrado.')
            return

        itens = self._listar_itens(kit_id)
        total_unidades = 0
        for item_id, nome, quantidade in itens:
            self.lista.insert('', 'end', iid=str(item_id), values=(nome, quantidade))
            total_unidades += quantidade

        qtd_itens = len(itens)
        rotulo_itens = '1 item' if qtd_itens == 1 else f'{qtd_itens} itens'
        rotulo_unidades = '1 unidade' if total_unidades == 1 else f'{total_unidades} unidades'
        self.status.configure(text=f'{rotulo_itens} · {rotulo_unidades}')

    def validar(self):
        """Devolve um ItemKit ou None. As regras são as do domínio (A04 e A05); a janela só mostra as mensagens.
        Confira os dois campos e mostre os dois erros de uma vez, com a mensagem que o domínio deu."""
        nome_texto = self.nome.get()
        qtd_texto = self.quantidade.get()

        nome_ok = None
        erro_nome_msg = ''
        try:
            ItemKit(nome_texto, 1)
            nome_ok = nome_texto.strip()
        except ValueError as exc:
            erro_nome_msg = str(exc)

        qtd_ok = None
        erro_qtd_msg = ''
        try:
            qtd_ok = ler_quantidade(qtd_texto)
        except (ValueError, QuantidadeInvalida) as exc:
            erro_qtd_msg = str(exc)

        if erro_nome_msg:
            self.erro_nome.configure(text=erro_nome_msg)
            self.nome.configure(border_color=VERMELHO)
        else:
            self.erro_nome.configure(text='')
            self.nome.configure(border_color=self._borda_padrao)

        if erro_qtd_msg:
            self.erro_quantidade.configure(text=erro_qtd_msg)
            self.quantidade.configure(border_color=VERMELHO)
        else:
            self.erro_quantidade.configure(text='')
            self.quantidade.configure(border_color=self._borda_padrao)

        if erro_nome_msg or erro_qtd_msg:
            return None

        try:
            return ItemKit(nome_ok, qtd_ok)
        except ValueError as exc:
            self.aviso.configure(text=str(exc), text_color=VERMELHO)
            return None

    def confirmar(self):
        """O que o botão Adicionar e o Enter fazem: validar, entregar a self._adicionar(kit, item),
        mostrar a recusa (LookupError ou ValueError) sem perder o que foi digitado, ou limpar os campos,
        avisar Adicionado: Nome (quantidade). e mostrar a lista de novo."""
        item = self.validar()
        if item is None:
            return

        kit_id = self._kits.get(self.kit.get())
        if kit_id is None:
            self.aviso.configure(text='Nenhum kit selecionado.', text_color=VERMELHO)
            return

        try:
            self._adicionar(kit_id, item)
        except (LookupError, ValueError) as exc:
            self.aviso.configure(text=f'Não adicionado: {exc}', text_color=VERMELHO)
            return

        self.nome.delete(0, 'end')
        self.quantidade.delete(0, 'end')
        self.erro_nome.configure(text='')
        self.erro_quantidade.configure(text='')
        self.nome.configure(border_color=self._borda_padrao)
        self.quantidade.configure(border_color=self._borda_padrao)
        self.aviso.configure(text=f'Adicionado: {item.nome} ({item.quantidade}).', text_color=VERDE)
        self.mostrar()
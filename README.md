# Controle de Kits e Equipamentos

Aplicativo para cadastro, reserva e devolução de kits e equipamentos do laboratório.

## Estrutura do projeto
- `docs/`: documentação de requisitos, critérios de aceite e rastreabilidade.
- `src/`: código-fonte da aplicação e regras de domínio.
- `tests/`: testes automatizados.

## Banco de dados (A06)

### Requisitos

- **Se o `.venv`** ainda não existir na raiz do projeto, crie e ative no PowerShell:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
- **Python 3.12 ou superior** com o ambiente virtual `.venv` configurado na raiz do projeto (o módulo `sqlite3` já vem embutido; não é necessário instalar pacotes extras).
- **Shell:** PowerShell executado a partir da raiz do projeto.
- **Convenção de dados de teste:** utilizar textos sem acento nesta etapa (codificação de caracteres é tratada na A18).
- **Estado inicial limpo:** apagar `kits.db` antes de iniciar a sequência para garantir que os IDs e resultados sejam reproduzíveis.

### Ordem de execucao (na raiz do projeto)
1. Remover `kits.db` antigo (se existir) e criar o esquema em um banco novo com `sql\esquema.sql`:
   ```powershell
   Remove-Item kits.db -ErrorAction SilentlyContinue
   Get-Content sql\esquema.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db
2. Popular as tabelas com os registros iniciais usando sql\dados.sql:
Get-Content sql\dados.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db

3. Executar as consultas e alterações de sql\operacoes.sql: Get-Content sql\operacoes.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db

4. Executar o teste de integridade referencial com sql\integridade.sql: Get-Content sql\integridade.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db

### Resultados esperados

**sql\esquema.sql:** ativa PRAGMA foreign_keys = ON, retorna (1,) na consulta do PRAGMA e cria as tabelas kit e item sem erros.

**sql\dados.sql:** insere 2 kits (id 1 e 2) e 3 itens (id 1, 2 e 3), sendo um Cabo no kit 1 (quantidade = 3), um Roteador no kit 1 (quantidade = 1) e outro Cabo no kit 2 (quantidade = 2).

**sql\operacoes.sql:**

Exibe a listagem filtrada e ordenada por nome (ASC).

Exibe a junção (INNER JOIN) de cada item com o nome do respectivo kit (Redes ou Suporte).

Mostra os dois Cabo antes e depois do UPDATE, evidenciando que apenas o Cabo do kit 1 mudou de quantidade.

Mostra todos os itens antes e depois do DELETE, evidenciando que o Roteador foi removido e os demais itens continuaram no banco.

**sql\integridade.sql:** retorna (1,) para PRAGMA foreign_keys, exibe contagem (0,) antes da tentativa de inserção no kit_id = 999, dispara erro de FOREIGN KEY constraint failed ao tentar inserir o item em kit inexistente e mantém a contagem (0,) depois.

### Evidencias
- Linha alterada: item Cabo (id = 1, kit_id = 1) teve a quantidade atualizada de 3 para 10 no UPDATE.
- Linha removida: item Roteador (id = 2, kit_id = 1, quantidade = 1) foi excluído no DELETE.
- Linha intacta: item Cabo (id = 3, kit_id = 2) permaneceu com quantidade = 2 após o UPDATE e o DELETE.
- Teste de integridade: a tentativa de inserir item com kit_id = 999 falhou com FOREIGN KEY constraint failed, mantendo a contagem de itens do kit 999 em 0 antes e depois.

## Conexão com o banco

### Onde fica o banco

O arquivo `kits.db` fica na **raiz do projeto** e o caminho padrão é resolvido por `caminho_banco()` em `kits/banco.py` a partir de `__file__`, independentemente da pasta de onde o comando for executado.

Para recriar o banco do zero no PowerShell (a partir da raiz do projeto):
```powershell
Remove-Item kits.db -ErrorAction SilentlyContinue
Get-Content sql\esquema.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db
Get-Content sql\dados.sql -Raw | .\.venv\Scripts\python.exe -m sqlite3 kits.db
```

### O que conexao_banco garante
- Chaves estrangeiras ativas (PRAGMA foreign_keys = ON): abre a conexão via abrir(), recusa caminhos inexistentes com FileNotFoundError sem criar arquivo vazio e liga a checagem de chaves estrangeiras na conexão.

- Faz commit() se o bloco terminar sem erro e rollback() (relançando a exceção) se ocorrer falha no meio do bloco.

- Fechamento garantido: encerra a conexão no finally em qualquer cenário (sucesso ou erro), evitando conexões abertas.

### Exemplo de uso
```python
with conexao_banco() as con:
    con.execute("INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Mouse', 2)")
```

### Como conferir

Recrie o kits.db usando os comandos da seção Onde fica o banco acima.

Rode os testes unitários do módulo de conexão: .\\.venv\Scripts\python.exe -m unittest discover -s tests -v

Resultado esperado: todos os testes do tests/test_banco.py passam (OK).

Rode o script de verificação de transação: .\\.venv\Scripts\python.exe verificar_ciclo.py

Resultado esperado: exibe a contagem inicial (Itens antes: ...), a mensagem de recusa da chave estrangeira (Recusado: FOREIGN KEY constraint failed) e a contagem final igual à inicial (Itens depois: ...), provando que nenhum registro parcial ficou gravado.

## Banco MySQL

### Requisitos

* **Servidor MySQL 8.4** instalado e em execução (ex.: serviço local na porta `3306`).
* **Cliente `mysql` no `PATH`** do sistema (para rodar scripts `.sql` via terminal e verificar o banco).
* **Ambiente Python configurado** com o conector do MySQL listado em `requirements.txt` instalado no ambiente virtual (ex.: `.venv`).

### Preparar o banco (uma vez por máquina)

Com o serviço do MySQL rodando e sabendo a senha do usuário `root`, abra o terminal na raiz do projeto:

1. **Conectar como `root` e criar o usuário da aplicação (`kits_app`) e os bancos (`kits` e `kits_teste`):**

   ```powershell
   mysql -u root -p
   ```

2. No prompt mysql>, execute (ajuste a senha conforme o seu ambiente/combinado da turma):

    CREATE USER IF NOT EXISTS 'kits_app'@'localhost' IDENTIFIED BY 'SUA_SENHA_AQUI';

    CREATE DATABASE IF NOT EXISTS kits CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

    CREATE DATABASE IF NOT EXISTS kits_teste CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

    GRANT ALL PRIVILEGES ON kits.* TO 'kits_app'@'localhost';

    GRANT ALL PRIVILEGES ON kits_teste.* TO 'kits_app'@'localhost';

    FLUSH PRIVILEGES;

    EXIT;

3. Criar as tabelas e popular os dados iniciais no banco kits:
    ```powershell
    mysql -u kits_app -p kits < sql/mysql/esquema.sql

    mysql -u kits_app -p kits < sql/mysql/dados.sql
    ```

4. Criar o banco.ini a partir do arquivo de exemplo:

    Copie o arquivo modelo na raiz do projeto e preencha a senha configurada para kits_app:

    ```powershell
    Copy-Item banco.exemplo.ini banco.ini

    [mysql]
    host = localhost
    port = 3306
    user = kits_app
    password = SUA_SENHA_AQUI
    database = kits

    [teste]
    host = localhost
    port = 3306
    user = kits_app
    password = SUA_SENHA_AQUI
    database = kits_teste
    ```

### Como o código usa o banco

conexao_banco (kits/banco.py): abre a conexão com o MySQL usando os parâmetros lidos por ler_config (seção mysql na aplicação e seção teste nos testes), gerencia o ciclo de vida da conexão/cursor com segurança em caso de erro e evita credenciais fixas no código.

Repositório (kits/repositorio.py):

Usa consultas parametrizadas (%s) em inserir_item, buscar_itens e carregar_kit, impedindo quebra de sintaxe por aspas/apóstrofos e SQL injection.

Isola buscas por kit_id e ordena resultados por id.

Traduz os registros do banco para os objetos do domínio (Kit e ItemKit) e levanta LookupError quando um kit não existe.

buscar.py: lê KIT e TRECHO da linha de comando, valida que KIT seja um número inteiro, consulta via conexao_banco e buscar_itens e não contém senha no código.

### Como conferir

1. Recriar os dados do banco kits e rodar os testes unitários:

    ```powershell
    mysql -u kits_app -p kits < sql/mysql/esquema.sql
    mysql -u kits_app -p kits < sql/mysql/dados.sql
    python -m unittest tests/test_repositorio.py
    ```
    Resultado esperado: Ran 6 tests ... OK (os 6 testes passam).

2. Testar os relatos na busca (buscar.py):

    Relato 1 (apóstrofo no trecho):

    python buscar.py 1 "D'Avila"

    **Resultado esperado:** `Nenhum item encontrado.` (sem erro de sintaxe do MySQL).

    Relato 2 (tentativa de injeção no trecho):

    python buscar.py 1 "' OR 1=1 -- "

    **Resultado esperado:** `Nenhum item encontrado.` (sem vazar itens de outros kits).

    Busca válida:

    python buscar.py 1 Cabo

    **Resultado esperado:** `(1, 'Cabo', 3)` (ou o registro correspondente no banco recriado).

## Retirada e remoção

### Regras

- **Sempre pelo id.** O nome se repete entre kits (há um Cabo no kit 1 e outro no kit 2). Por nome, uma remoção atinge os dois.
- **Estoque zerado é válido.** O banco aceita `quantidade >= 0`. Retirar tudo deixa o saldo em 0.
- **Quantidade a retirar:** inteiro maior que zero. Zero, negativo, texto e `bool` são recusados.
- **Kit com itens é recusado.** Para remover um kit, remova antes os itens dele.
- **Sem `ON DELETE CASCADE`** na chave `fk_item_kit`. É ela que faz o banco recusar a remoção de um kit com itens.

### Atualizar um banco kits da A08

A migração troca o CHECK da quantidade (de `> 0` para `>= 0`) sem apagar dados. Rode na raiz do projeto:

```bash
mysql -u root -p kits -e "source sql/mysql/migracao_a09.sql"
```

Se `mysql` não for reconhecido, use o caminho completo do `mysql.exe` ou o MySQL Workbench.

Confira o resultado:

```sql
SHOW CREATE TABLE item;
```

Esperado:

- existe `chk_item_quantidade_nao_negativa CHECK (quantidade >= 0)`;
- não existe `chk_item_quantidade_positiva`;
- a linha `fk_item_kit` termina **sem** `ON DELETE CASCADE`.

Se a chave tiver `ON DELETE CASCADE`, troque-a:

```sql
ALTER TABLE item DROP FOREIGN KEY fk_item_kit;
ALTER TABLE item ADD CONSTRAINT fk_item_kit FOREIGN KEY (kit_id) REFERENCES kit (id);
```

A migração pode rodar mais de uma vez. Um banco novo já nasce certo com `sql/mysql/esquema.sql`.

### Como o código garante

Todas as funções estão em `kits/repositorio.py`. Valores sempre vão por parâmetro (`%s`).

- **`retirar(con, item_id, quantidade)`**
  - Recusa quantidade que não seja inteiro positivo (`QuantidadeInvalida`).
  - Desconta num único `UPDATE ... SET quantidade = quantidade - %s WHERE id = %s AND quantidade >= %s`. Não lê o saldo para subtrair no Python. Por isso duas retiradas ao mesmo tempo não se perdem.
  - Nenhuma linha mudou: item inexistente levanta `LookupError`. Saldo insuficiente levanta `QuantidadeInvalida`, e o saldo não muda.
  - Devolve o saldo novo.
- **`remover_item(con, item_id)`**
  - Apaga só a linha daquele id.
  - Id inexistente levanta `LookupError`.
- **`remover_kit(con, kit_id)`**
  - Apaga o kit pelo id.
  - Se o banco recusar com o erro 1451 (kit com itens), levanta `KitComItens` e o kit continua lá.
  - Kit inexistente levanta `LookupError`. Outros erros seguem como vieram.
  - Esta função faz `commit` e `rollback` por conta própria.

### Como conferir

Rode os comandos na raiz do projeto, nesta ordem.

**1. Testes.** Usam o banco `kits_teste`, que eles recriam a cada teste. O banco `kits` não é tocado.

```bash
python -m unittest tests.test_retirada -v
```

Esperado: `Ran 7 tests` e `OK`.

**2. Concorrência.** Três técnicos retiram 1 Notebook (item 2) ao mesmo tempo. O script põe o saldo em 2 antes de começar e altera o banco `kits`.

```bash
python verificar_concorrencia.py
```

Esperado:

```text
Saldo antes: 2
Retiradas aceitas: 2
Retiradas recusadas: 1
Saldo depois: 0
Estoque confere
```

Se aparecer `ERRO: uma retirada se perdeu`, o desconto não está sendo feito no banco.

**3. Recriar os dados.** O passo 2 deixou o Notebook com 0. Recrie o banco com os dados de exemplo (isso apaga as tabelas `kit` e `item`):

```bash
mysql -u root -p kits -e "source sql/mysql/esquema.sql"
mysql -u root -p kits -e "source sql/mysql/dados.sql"
```

Os dados são: kit 1 com Cabo (id 1, saldo 3) e Notebook (id 2, saldo 2); kit 2 com Cabo (id 3, saldo 5).

**4. Script de linha de comando.** Uso:

```text
python estoque.py retirar ITEM_ID QUANTIDADE
python estoque.py remover ITEM_ID
python estoque.py remover-kit KIT_ID
```

Rode na ordem, com os dados recém-criados:

| Comando | Resultado esperado |
|---|---|
| `python estoque.py retirar 2 5` | `Recusado: Não dá para retirar 5 de Notebook (id 2): há 2 em estoque.` |
| `python estoque.py retirar 2 1` | Pergunta `Retirar 1? (s/n)`. Responda `s`: `Novo saldo: 1` |
| `python estoque.py remover 1` | `Removido.` (só o Cabo do kit 1) |
| `python estoque.py remover-kit 1` | `Recusado: Kit 1 ainda tem itens` |
| `python estoque.py remover Cabo` | Mostra o uso (nome no lugar de id) |
| `python estoque.py remover 99` | `Recusado: Item com id 99 não encontrado.` |

## Transferência entre kits

### Regras

- **Tudo ou nada (atomicidade):** mover unidades de um item entre kits envolve três passos: descontar o saldo da origem, somar (ou criar) o item de mesmo nome no kit de destino e gravar a linha correspondente na tabela `movimentacao`. Ou os três passos são confirmados juntos (`COMMIT`), ou nenhum efeito permanece no banco (`ROLLBACK`).
- **Histórico imutável:** toda transferência concluída gera uma linha em `movimentacao` (`item_origem_id`, `item_destino_id`, `quantidade`, `ocorrido_em`), recusando quantidades menores ou iguais a zero pela restrição `chk_movimentacao_quantidade_positiva` (`CHECK (quantidade > 0)`).
- **Sem comandos de estrutura (DDL) dentro da transação:** comandos como `CREATE TABLE` ou `ALTER TABLE` provocam *commit* implícito no MySQL e quebram o controle transacional; alterações de estrutura ficam restritas aos scripts SQL (`esquema.sql` e `migracao_a10.sql`).
- **Validações de domínio:** não são permitidas transferências com quantidade não positiva, item de origem inexistente, kit de destino igual ao kit de origem, saldo insuficiente na origem ou kit de destino inexistente.

### Atualizar um banco kits da A09

Para adicionar a tabela `movimentacao` a um banco `kits` já existente da A09 sem apagar os kits e itens cadastrados, execute o script de migração no cliente MySQL:

```sql
SOURCE sql/mysql/migracao_a10.sql;
```

Para recriar o banco completo do zero (incluindo kit, item e movimentacao na ordem correta de dependências), execute:

```sql
SOURCE sql/mysql/esquema.sql;
SOURCE sql/mysql/dados.sql;
```

### Como o código garante

em_transacao (kits/banco.py): executa a operação dentro de conexao_banco, confirmando (commit) apenas se tudo terminar sem exceções e desfazendo (rollback) em caso de erro. Se ocorrer um deadlock no MySQL (errno 1213), a transação inteira é executada novamente em uma nova conexão até o limite de tentativas (padrão 3); outros erros (como 1452) e o deadlock da última tentativa são propagados imediatamente.

transferir (kits/repositorio.py): trava as linhas envolvidas com SELECT ... FOR UPDATE antes de decidir ou alterar saldos, evitando condições de corrida (lost updates) em acessos simultâneos. Não executa commit, rollback nem CREATE TABLE internamente, delegando o ciclo transacional a quem chama via em_transacao.

### Como conferir

Com o ambiente virtual ativo e o banco.ini configurado na raiz do projeto:

Rodar a suíte de testes automatizados:

**python -m unittest discover -s tests**

Resultado esperado: todos os testes passam (OK), incluindo os 7 testes de tests/test_transferencia.py (concorrência, rollback em saldo insuficiente, kit inexistente e repetição após deadlock).

Testar concorrência entre dois técnicos (verificar_transferencias.py):

**python verificar_transferencias.py**

Resultado esperado:

Cabos antes: 20

Transferências feitas: 10

Transferências com erro: 0

Cabos depois: 20

Movimentações novas: 10

Total confere

Executar transferências pela linha de comando (transferir.py):

**python transferir.py ITEM_ID KIT_DESTINO QUANTIDADE**

Exemplos com o banco recriado (esquema.sql + dados.sql):

python transferir.py 1 9 1 -> exibe Recusado: Kit de destino com id 9 não encontrado. e mantém o item 1 com saldo 3.

python transferir.py 2 2 3 -> exibe Recusado: Saldo insuficiente no item 2: disponível 2, solicitado 3.

python transferir.py 2 2 2 -> exibe Transferido., zera o item 2 no kit 1 e cria Notebook com quantidade 2 no kit 2.

python transferir.py 1 2 1 -> exibe Uso: python transferir.py ITEM_ID KIT_DESTINO QUANTIDADE.

## Janela de itens

Interface desktop feita com `CustomTkinter` para visualizar os itens cadastrados em cada kit de manutenção.

- **O que ela faz hoje:** abre automaticamente no primeiro kit em ordem alfabética, exibe os itens (`Item` e `Quantidade`) em uma tabela com barra de rolagem que acompanha o redimensionamento da janela, atualiza o resumo no rodapé (total de itens e unidades) e permite alternar entre os kits pelo seletor do topo, sempre buscando os dados mais recentes do banco a cada troca.
- **O que ainda não faz:** o formulário lateral (`Novo item`, com os campos `Nome`, `Quantidade` e o botão `Adicionar`) já está na tela, mas o botão permanece desativado (`disabled`) até a próxima entrega (A12), quando será ligado ao cadastro de novos itens.

### Instalar

Com o ambiente virtual (`.venv`) ativado na raiz do projeto, instale as dependências listadas no `requirements.txt` (incluindo `customtkinter` e `mysql-connector-python`):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Certifique-se também de que o arquivo banco.ini na raiz está configurado com as credenciais do MySQL e que os scripts esquema.sql e dados.sql já foram executados no banco kits.

### Abrir

Na raiz do projeto, execute:

**.\\.venv\Scripts\python.exe abrir_janela.py**

### Como o código está organizado

A responsabilidade da interface foi separada do acesso ao banco de dados:

kits/janela.py (JanelaItens): cuida apenas da interface gráfica (CustomTkinter e ttk.Treeview). Não importa nada do MySQL nem conhece SQL; recebe por parâmetro as funções que fornecem a lista de kits e os itens de cada kit.

abrir_janela.py (fontes): faz a ponte entre a janela e o banco de dados. Entrega para JanelaItens as funções kits() e itens(kit_id), abrindo e fechando uma conexão curta via conexao_banco a cada consulta para evitar leituras desatualizadas.

kits/repositorio.py (listar_kits e listar_itens): concentra as consultas SQL parametrizadas que buscam os kits em ordem alfabética e os itens de um kit na ordem de cadastro.

### Como conferir

Para rodar todos os testes do projeto:

**.\\.venv\Scripts\python.exe -m unittest -v**

Os testes da interface estão divididos conforme a necessidade do banco de dados:

Sem MySQL (tests/test_janela.py): roda os 7 testes da JanelaItens usando dados em memória (valida seleção inicial, troca de kit sem duplicar linhas, barra de status, crescimento da lista ao redimensionar a janela, botão Adicionar desativado e estado sem kits).

PowerShell
.\\.venv\Scripts\python.exe -m unittest tests/test_janela.py -v

Com MySQL (tests/test_fontes.py e demais testes de repositório/transferência): exige o servidor MySQL ativo e o banco kits_teste configurado no banco.ini para recriar as tabelas a cada teste e verificar a integração real com o banco (incluindo a visibilidade de registros gravados por outra conexão).

PowerShell
.\\.venv\Scripts\python.exe -m unittest tests/test_fontes.py -v

## Cadastro pela janela

### O que já funciona

* O formulário lateral (**Novo item**) valida os campos **Nome** e **Quantidade** usando as regras do domínio (`ItemKit` e `ler_quantidade`) ao clicar em **Adicionar** ou pressionar **Enter** em qualquer um dos campos.
* Erros nos dois campos são exibidos simultaneamente em vermelho logo abaixo de cada entrada, usando as mensagens exatas do domínio.
* Digitar qualquer tecla (exceto **Enter**) em um campo apaga imediatamente o erro e o destaque daquele campo, sem apagar o erro do outro.
* Quando os dados são válidos, o formulário entrega o `ItemKit` ao *callback* `adicionar`, limpa os campos, exibe a confirmação em verde (`Adicionado: <Nome> (<quantidade>).`) e atualiza a lista e o rodapé.

### O que ainda não grava

* Nesta etapa (A12), a janela ainda **não persiste** os novos itens no banco MySQL.
* Em `abrir_janela.py`, o terceiro argumento passado para `JanelaItens` é a função `anotar(kit_id, item)`, que apenas imprime no terminal `Para gravar no kit <id>: <Nome> (<quantidade>)`.
* Na próxima etapa (A13), a gravação real será conectada substituindo `anotar` em `abrir_janela.py` pela função de persistência no banco, sem alterar `kits/janela.py`.

### Como a janela fala com o resto

* `kits/janela.py` não importa módulos de banco de dados nem executa SQL; toda a comunicação acontece por funções recebidas no `__init__(listar_kits, listar_itens, adicionar)`.
* **Contrato de `adicionar(kit_id, item)`:**
  * **Recebe:** o `kit_id` (`int`) selecionado no topo e um `ItemKit` já validado (com `nome` limpo e `quantidade` inteira maior que zero).
  * **Aceita:** retorna normalmente quando a operação é concluída.
  * **Recusa:** pode levantar `LookupError` ou `ValueError` com o motivo da recusa; a janela exibe `Não adicionado: <mensagem>` em vermelho abaixo do botão e preserva o texto digitado nos campos. Outras exceções (defeitos de código) não são escondidas.

### Como conferir

1. **Rodar a suíte de testes automatizados:**
   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests
   ```

   Confirma que todos os testes (incluindo os 14 testes de tests/test_janela.py) passam.

   Testar manualmente com o MySQL ativo:

   **.\\.venv\Scripts\python.exe abrir_janela.py**

   Provocar os dois erros juntos: deixe Nome em branco (ou só espaços), digite dez (ou 0 / -1) em Quantidade e clique em Adicionar (ou pressione Enter). Os dois rótulos de erro aparecem em vermelho e nada é impresso no terminal.

    Limpar erro ao digitar: digite qualquer caractere em um dos campos e verifique que apenas o erro daquele campo desaparece.

    Cadastro válido: preencha Nome com Alicate e Quantidade com 4, depois clique em Adicionar ou pressione Enter. Os campos são limpos, o aviso Adicionado: Alicate (4). aparece em verde e o terminal exibe Para gravar no kit 1: Alicate (4).
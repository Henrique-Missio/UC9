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
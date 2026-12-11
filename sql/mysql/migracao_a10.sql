-- sql/mysql/migracao_a10.sql: acrescenta o histórico a um banco kits da A09, sem mexer nos dados.
-- Antes de escrever, responda nos comentários:
-- 1. Que colunas uma linha do histórico precisa para dizer de onde saiu, para onde foi, quanto e quando?
-- 2. Que regra impede uma movimentação de zero ou negativa? Dê nome a ela.
-- 3. O histórico deve ter chave estrangeira para item? O que aconteceria ao remover um item que já foi transferido?
-- Depois escreva o comando, e acrescente a mesma tabela ao sql/mysql/esquema.sql
-- (lembre do DROP TABLE IF EXISTS, na ordem certa).

USE kits;

CREATE TABLE IF NOT EXISTS movimentacao (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_origem_id INT NOT NULL,
    item_destino_id INT NOT NULL,
    quantidade INT NOT NULL,
    ocorrido_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_movimentacao_quantidade_positiva CHECK (quantidade > 0),
    CONSTRAINT fk_movimentacao_item_origem FOREIGN KEY (item_origem_id) REFERENCES item (id),
    CONSTRAINT fk_movimentacao_item_destino FOREIGN KEY (item_destino_id) REFERENCES item (id)
);
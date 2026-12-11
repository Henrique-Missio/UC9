-- Apaga tabelas na ordem correta (item antes de kit) para permitir reexecução.
DROP TABLE IF EXISTS movimentacao;

DROP TABLE IF EXISTS item;

DROP TABLE IF EXISTS kit;

-- Tabela kit: id e nome.
CREATE TABLE kit (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    CONSTRAINT chk_kit_nome_nao_vazio CHECK (CHAR_LENGTH(TRIM(nome)) > 0)
);

-- Tabela item: id, ligacao com o kit, nome e quantidade positiva.
CREATE TABLE item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kit_id INT NOT NULL,
    nome VARCHAR(120) NOT NULL,
    quantidade INT NOT NULL,
    CONSTRAINT chk_item_nome_nao_vazio CHECK (CHAR_LENGTH(TRIM(nome)) > 0),
    CONSTRAINT chk_item_quantidade_nao_negativa CHECK (quantidade >= 0),
    CONSTRAINT fk_item_kit FOREIGN KEY (kit_id) REFERENCES kit (id)
);

CREATE TABLE movimentacao (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_origem_id INT NOT NULL,
    item_destino_id INT NOT NULL,
    quantidade INT NOT NULL,
    ocorrido_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_movimentacao_quantidade_positiva CHECK (quantidade > 0),
    CONSTRAINT fk_movimentacao_item_origem FOREIGN KEY (item_origem_id) REFERENCES item (id),
    CONSTRAINT fk_movimentacao_item_destino FOREIGN KEY (item_destino_id) REFERENCES item (id)
);
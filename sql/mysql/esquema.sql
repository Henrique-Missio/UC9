-- Apaga tabelas na ordem correta (item antes de kit) para permitir reexecução.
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
    CONSTRAINT chk_item_quantidade_positiva CHECK (quantidade > 0),
    CONSTRAINT fk_item_kit FOREIGN KEY (kit_id) REFERENCES kit (id) ON DELETE CASCADE
);
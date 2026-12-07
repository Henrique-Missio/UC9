PRAGMA foreign_keys = ON;
PRAGMA foreign_keys;

-- Contagem antes.

SELECT COUNT(*) AS total_itens_kit_inexistente FROM item WHERE kit_id = 999;

-- Tentativa de item em kit inexistente.

INSERT INTO item (kit_id, nome, quantidade) VALUES (999, 'Item Fantasma', 1);

-- Contagem depois.

SELECT COUNT(*) AS total_itens_kit_inexistente FROM item WHERE kit_id = 999;
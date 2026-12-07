PRAGMA foreign_keys = ON;

-- 1. Listagem filtrada e ordenada.

SELECT * FROM item WHERE quantidade > 1 ORDER BY nome ASC;

-- 2. Item com o nome do kit (juncao).

SELECT
    item.id AS item_id,
    item.nome AS item_nome,
    item.quantidade,
    kit.nome AS kit_nome
FROM item INNER JOIN kit ON item.kit_id = kit.id;

-- 3. Alterar apenas um Cabo: SELECT antes, UPDATE, SELECT depois.

SELECT * FROM item WHERE nome = 'Cabo';
UPDATE item SET quantidade = 10 WHERE id = 1;
SELECT * FROM item WHERE nome = 'Cabo';

-- 4. Remover um item: SELECT antes, DELETE, SELECT depois.

SELECT * FROM item;
DELETE FROM item WHERE id = 2;
SELECT * FROM item;
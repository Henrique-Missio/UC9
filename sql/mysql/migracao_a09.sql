-- A09: ajusta o banco kits que já existe, sem apagar os dados.
-- 1. Descubra o nome do CHECK da quantidade: SHOW CREATE TABLE item\G
-- 2. Apague esse CHECK.
-- 3. Crie de novo com nome escolhido por você, aceitando zero.
-- Depois, mude também o sql/mysql/esquema.sql, para que um banco novo já nasça assim.

USE kits;

SET
    @check_nome := (
        SELECT tc.CONSTRAINT_NAME
        FROM information_schema.TABLE_CONSTRAINTS tc
            JOIN information_schema.CHECK_CONSTRAINTS cc ON cc.CONSTRAINT_SCHEMA = tc.CONSTRAINT_SCHEMA
            AND cc.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
        WHERE
            tc.TABLE_SCHEMA = DATABASE()
            AND tc.TABLE_NAME = 'item'
            AND tc.CONSTRAINT_TYPE = 'CHECK'
            AND cc.CHECK_CLAUSE LIKE '%quantidade%'
        LIMIT 1
    );

SET
    @sql_drop_check := IF(
        @check_nome IS NOT NULL,
        CONCAT(
            'ALTER TABLE item DROP CHECK `',
            REPLACE (@check_nome, '`', '``'),
                '`'
        ),
        'SELECT 1'
    );

PREPARE stmt_drop FROM @sql_drop_check;

EXECUTE stmt_drop;

DEALLOCATE PREPARE stmt_drop;

ALTER TABLE item
ADD CONSTRAINT chk_item_quantidade_nao_negativa CHECK (quantidade >= 0);
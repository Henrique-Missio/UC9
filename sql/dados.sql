PRAGMA foreign_keys = ON;

-- Dois kits ficticios.

INSERT INTO kit (id, nome) VALUES (1, 'Redes'), (2, 'Suporte');

-- Tres itens: um Cabo em cada kit.

INSERT INTO item (id, kit_id, nome, quantidade) VALUES (1, 1, 'Cabo', 3), (2, 1, 'Roteador', 1), (3, 2, 'Cabo', 2);
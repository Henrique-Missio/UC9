
-- Dois kits ficticios.

INSERT INTO kit (id, nome) VALUES (1, 'Treinamento Redes'), (2, 'Suporte');

-- Tres itens: um Cabo em cada kit.

INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Cabo', 3);

INSERT INTO item (kit_id, nome, quantidade) VALUES (1, 'Notebook', 2);

INSERT INTO item (kit_id, nome, quantidade) VALUES (2, 'Cabo', 5);
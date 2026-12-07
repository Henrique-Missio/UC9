PRAGMA foreign_keys = ON;
PRAGMA foreign_keys;

-- Tabela kit: id e nome.

CREATE TABLE kit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0)
);

-- Tabela item: id, ligacao com o kit, nome e quantidade positiva.

CREATE TABLE item (
id INTEGER PRIMARY KEY AUTOINCREMENT,
kit_id INTEGER NOT NULL,
nome TEXT NOT NULL CHECK(length(trim(nome)) > 0),
quantidade INTEGER NOT NULL CHECK(quantidade > 0),
FOREIGN KEY (kit_id) REFERENCES kit(id) ON DELETE CASCADE
);
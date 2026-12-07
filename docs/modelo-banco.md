# Modelo do banco dos kits

## Tabela kit
| coluna | tipo | regra |
|---|---|---|
| id | integer | primary key |
| nome | text | not null |

## Tabela item
| coluna | tipo | regra |
|---|---|---|
| id | integer | primary key |
| kit_id | integer | not null |
| nome | text | not null |
| quantidade | integer | not null |

## Cardinalidade
Um kit tem 0 ou vários itens; cada item pertence a 1 kit.

## O que aconteceu com self._itens do Kit
Na versão em memória, self._itens guardava as instâncias de ItemKit dentro do próprio objeto Kit. No modelo relacional, essa lista deixa de existir como coluna ou array dentro de kit: a relação passa a ser representada pela chave estrangeira item.kit_id apontando para kit.id e os itens de um kit passam a ser consultados via SELECT ... WHERE kit_id = ?.
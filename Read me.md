## Objetivo

Analisar as vendas e o estoque de uma loja de roupas com uma loja Online e 22 lojas físicas, para responder:

1. Quanto vale uma venda típica, e quais produtos e lojas mais faturam?
2. Como o estoque está distribuído pelas lojas e pelos continentes?
3. O estoque de cada loja combina com o quanto ela vende?

## Base de dados

| Tabela | O que guarda | Fato ou Dimensão? |
| :--- | :--- | :--- |
| CO.CUSTOMERS | Informações cadastrais de clientes | DIMENSÃO |
| CO.INVENTORY | Estoque de cada produto em cada loja | FATO |
| CO.ORDERS | Pedidos: data, cliente, loja e status (COMPLETE, CANCELLED, REFUNDED) | FATO |
| CO.ORDER_ITEMS | Itens de cada pedido: produto, preço cobrado e quantidade | FATO |
| CO.PRODUCTS | Produtos e preço de tabela | DIMENSÃO |
| CO.SHIPMENTS | Logística | FATO |
| CO.STORES | Lojas: nome (cidade), endereço, latitude e longitude. A loja Online não tem endereço | DIMENSÃO |

## Problemas a ser resolvido

Uma rede de lojas de roupas vende pela internet (loja Online) e em 22 lojas físicas espalhadas pelo mundo. A diretoria quer entender quanto vende, o que vende, onde vende e se o estoque de cada loja combina com as vendas.

## DESAFIO

A diretoria precisa de duas informações:

**Query 1 — Vendas por produto e loja**
- Objetivo: analisar o valor vendido por produto, por loja e ao longo do tempo.
- Relacionamento sugerido: ORDER_ITEMS com LEFT JOIN em ORDERS, PRODUCTS e STORES.

**Query 2 — Estoque por loja física (com localização)**
- Objetivo: analisar o estoque e a distribuição geográfica das lojas.
- Relacionamento sugerido: INVENTORY com LEFT JOIN em STORES e PRODUCTS.
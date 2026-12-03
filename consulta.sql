-- conhecendo a base de dados

select * from CO.STORES
select count(*) from CO.STORES


-- Quantos pedidos há em cada status?
SELECT order_status, COUNT(*) AS qtd_pedidos
FROM co.orders
GROUP BY order_status;

-- Com INNER JOIN, quantos produtos diferentes aparecem nos itens vendidos?
SELECT COUNT(DISTINCT p.product_id) AS produtos
FROM co.products p
INNER JOIN co.order_items oi ON oi.product_id = p.product_id;
```[cite: 8]
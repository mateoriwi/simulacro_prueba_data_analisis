-- Numero 1 --

SELECT SUM(ingreso)
FROM transacciones;

-- Numero 2 --

SELECT categorias.categoria, SUM(transacciones.ingreso)
FROM transacciones
JOIN productos
ON transacciones.id_producto = productos.id_producto
JOIN categorias
ON productos.id_categoria = categorias.id_categoria
GROUP BY categorias.categoria;

-- Numero 3 --

SELECT c.ciudad, SUM(t.ingreso) AS ingreso_total
FROM transacciones t
JOIN ciudades c
    ON t.id_ciudad = c.id_ciudad
GROUP BY c.ciudad
ORDER BY ingreso_total DESC;

-- Numero 4 --

SELECT v.vendedor, SUM(t.ingreso) AS ingreso_total
FROM transacciones t
JOIN vendedores v
    ON t.id_vendedor = v.id_vendedor
GROUP BY v.vendedor
ORDER BY ingreso_total DESC;
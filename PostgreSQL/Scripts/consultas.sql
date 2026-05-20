SELECT
    DATE(p.inicio)                              AS dia,
    TO_CHAR(p.inicio, 'HH24:MI')               AS hora_inicio,
    TO_CHAR(p.fin,    'HH24:MI')               AS hora_fin,
    p.duracion_min                              AS duracion_min,
    a.nombre_artistico                          AS artista,
    a.tipo_artista,
    e.nombre_escenario                          AS escenario,
    TO_CHAR(c.monto_pago, 'FM$999,999,999')     AS pago_contrato
FROM presentaciones p
JOIN artistas   a ON a.id_artista   = p.id_artista
JOIN escenarios e ON e.id_escenario = p.id_escenario
JOIN contratos  c ON c.id_contrato  = p.id_contrato
ORDER BY p.inicio;



SELECT
    tb.nombre                                           AS tipo_boleta,
    CASE tb.es_fullpass
        WHEN TRUE THEN 'Todos los días'
        ELSE 'Día ' || tb.dia_valido
    END                                                 AS acceso,
    TO_CHAR(tb.precio, 'FM$999,999')                   AS precio_unitario,
    tb.cupo_total,
    tb.cupo_vendido,
    tb.cupo_total - tb.cupo_vendido                    AS cupo_disponible,
    ROUND(tb.cupo_vendido * 100.0 / tb.cupo_total, 1) AS pct_ocupacion,
    TO_CHAR(COALESCE(sub.ingresos, 0), 'FM$999,999,999') AS ingresos_acumulados
FROM tipos_boleta tb
LEFT JOIN (
    SELECT
        id_tipo_boleta,
        SUM(total_pagado) AS ingresos,
        SUM(cantidad)     AS boletas_vendidas
    FROM ventas
    WHERE estado_venta = 'confirmada'
    GROUP BY id_tipo_boleta
) sub ON sub.id_tipo_boleta = tb.id_tipo_boleta
ORDER BY COALESCE(sub.ingresos, 0) DESC;



SELECT
    a.nombre_artistico                          AS artista,
    e.nombre_escenario                          AS escenario,
    DATE(p.inicio)                              AS fecha,
    TO_CHAR(p.inicio, 'HH24:MI')               AS hora_inicio,
    TO_CHAR(p.fin,    'HH24:MI')               AS hora_fin,
    p.duracion_min,
    tb.nombre                                   AS tipo_boleta_comprada,
    CASE tb.es_fullpass
        WHEN TRUE THEN 'Full Pass — accede a los 3 días'
        ELSE 'Boleta día ' || tb.dia_valido
             || ' — solo ' || TO_CHAR(DATE(p.inicio), 'DD Mon YYYY')
    END                                         AS razon_acceso
FROM ventas v
JOIN tipos_boleta   tb ON tb.id_tipo_boleta = v.id_tipo_boleta
JOIN presentaciones  p ON (
        tb.es_fullpass = TRUE
     OR tb.dia_valido = CASE DATE(p.inicio)
            WHEN '2026-06-12' THEN 1
            WHEN '2026-06-13' THEN 2
            WHEN '2026-06-14' THEN 3
        END
)
JOIN artistas        a ON a.id_artista   = p.id_artista
JOIN escenarios      e ON e.id_escenario = p.id_escenario
WHERE v.id_venta     = 1          
  AND v.estado_venta = 'confirmada'
ORDER BY p.inicio;

CREATE OR REPLACE PROCEDURE sp_reporte_ventas_dia_escenario(
    p_dia INTEGER DEFAULT NULL
)
LANGUAGE plpgsql AS $$
DECLARE
    v_nombre_dia  TEXT;
    v_fecha_inicio DATE;
    v_fecha_fin    DATE;
    v_rec          RECORD;
    v_total_boletas INT   := 0;
    v_total_ingresos NUMERIC := 0;
BEGIN
    -- Determinar rango de fechas según el día
    CASE p_dia
        WHEN 1 THEN
            v_nombre_dia   := 'Día 1 — Viernes 12 de junio';
            v_fecha_inicio := '2026-06-12';
            v_fecha_fin    := '2026-06-12';
        WHEN 2 THEN
            v_nombre_dia   := 'Día 2 — Sábado 13 de junio';
            v_fecha_inicio := '2026-06-13';
            v_fecha_fin    := '2026-06-13';
        WHEN 3 THEN
            v_nombre_dia   := 'Día 3 — Domingo 14 de junio';
            v_fecha_inicio := '2026-06-14';
            v_fecha_fin    := '2026-06-14';
        ELSE
            v_nombre_dia   := 'Festival completo (todos los días)';
            v_fecha_inicio := '2026-06-12';
            v_fecha_fin    := '2026-06-14';
    END CASE;

    RAISE NOTICE '=================================================';
    RAISE NOTICE 'TECNOCHICHARRON FESTIVAL 2026';
    RAISE NOTICE 'Reporte: %', v_nombre_dia;
    RAISE NOTICE '=================================================';

    RAISE NOTICE '';
    RAISE NOTICE '--- VENTAS POR TIPO DE BOLETA ---';
    FOR v_rec IN
        SELECT
            tb.nombre,
            SUM(v.cantidad)     AS boletas,
            SUM(v.total_pagado) AS ingresos
        FROM ventas v
        JOIN tipos_boleta tb ON tb.id_tipo_boleta = v.id_tipo_boleta
        WHERE v.estado_venta = 'confirmada'
          AND (
              p_dia IS NULL
              OR tb.es_fullpass = TRUE
              OR tb.dia_valido  = p_dia
          )
        GROUP BY tb.nombre
        ORDER BY ingresos DESC
    LOOP
        RAISE NOTICE '  %-22s | Boletas: % | Ingresos: $%',
            v_rec.nombre,
            v_rec.boletas,
            TO_CHAR(v_rec.ingresos, 'FM999,999,999');
        v_total_boletas  := v_total_boletas  + v_rec.boletas;
        v_total_ingresos := v_total_ingresos + v_rec.ingresos;
    END LOOP;

    RAISE NOTICE '';
    RAISE NOTICE '--- PRESENTACIONES POR ESCENARIO ---';
    FOR v_rec IN
        SELECT
            e.nombre_escenario,
            COUNT(p.id_presentacion)                         AS total,
            STRING_AGG(a.nombre_artistico, ', '
                ORDER BY p.inicio)                           AS artistas
        FROM presentaciones p
        JOIN escenarios e ON e.id_escenario = p.id_escenario
        JOIN artistas   a ON a.id_artista   = p.id_artista
        WHERE DATE(p.inicio) BETWEEN v_fecha_inicio AND v_fecha_fin
        GROUP BY e.nombre_escenario
        ORDER BY total DESC
    LOOP
        RAISE NOTICE '  %-28s | % presentaciones', v_rec.nombre_escenario, v_rec.total;
        RAISE NOTICE '    Artistas: %', v_rec.artistas;
    END LOOP;

    RAISE NOTICE '';
    RAISE NOTICE '--- RESUMEN ---';
    RAISE NOTICE '  Total boletas vendidas : %', v_total_boletas;
    RAISE NOTICE '  Total ingresos         : $%', TO_CHAR(v_total_ingresos, 'FM999,999,999');
    RAISE NOTICE '=================================================';
END;
$$;

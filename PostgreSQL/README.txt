TECNOCHICHARRON FESTIVAL 2026
Base de Datos Transaccional — PostgreSQL
Bases de Datos 2 · Avance 1 · 2026-1
 
 
ARCHIVOS:
1. tecnochicharron_festival_2026_v2.sql
2. presentaciones_fix.sql
3. indices_triggers_consultas_v3.sql
 
 
REQUISITOS:
- PostgreSQL 14 o superior
- psql, DBeaver, neon o pgAdmin
 
 
PASOS DE EJECUCIÓN:
 
PASO 1 — Crear la base de datos
 
    CREATE DATABASE tecnochicharron_db;
 
Luego conéctate a ella antes de continuar.
 
PASO 2 — Ejecutar el script principal
 
Ejecuta creacion_tablas.sql completo.
Crea las 8 tablas, la tabla de auditoría.
 
 
 
PASO 3 — Ejecutar los inserts de prueba
 
Ejecuta datos_prueba.sql
Inserta datos de prueba para las 8 tablas.
 
 
PASO 4 — Ejecutar índices, triggers, procedimiento y consultas
 
Ejecuta:
- triggers.sql
- procedimientos.sql
- consultas.sql
 
Para probar el trigger de aforo:
 
    INSERT INTO ventas (id_asistente, id_tipo_boleta, cantidad, total_pagado, metodo_pago)
    VALUES (1, 2, 99999, 0, 'nequi');
    -- Debe lanzar error de cupo insuficiente.
 
Para probar el trigger de auditoría:
 
    UPDATE presentaciones SET estado = 'cancelada' WHERE id_presentacion = 1;
    SELECT * FROM auditoria_presentaciones;
 
Para ejecutar el procedimiento almacenado:
 
    CALL sp_reporte_ventas_dia_escenario(1);    -- día 1
    CALL sp_reporte_ventas_dia_escenario(2);    -- día 2
    CALL sp_reporte_ventas_dia_escenario(3);    -- día 3
    CALL sp_reporte_ventas_dia_escenario(NULL); -- todos los días
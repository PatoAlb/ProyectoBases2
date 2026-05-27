TECNOCHICHARRON FESTIVAL 2026
Entrega Final — Bases de Datos 2 · 2026-1
================================================


ESTRUCTURA DEL PROYECTO
-----------------------
scripts_postgresql/
  creacion_tablas.sql              Tablas, constraints e indices
  datos_prueba.sql                 Datos de prueba (sin presentaciones)
  triggers.sql                     2 triggers con funciones
  procedimientos.sql               Procedimiento almacenado y 3 vistas
  consultas.sql                    3 consultas significativas

scripts_mongodb/
  creacion_colecciones.js   4 colecciones con validacion de esquema
  datos_prueba.js           30 documentos por coleccion
  consultas.js              3 consultas con aggregation pipeline

integracion/
  integracion.py     	Script Python (2 casos de uso)
  README_ejecucion.md   Instrucciones del script

Informe_Final.pdf           Documento consolidado del proyecto
README.txt                  Este archivo


REQUISITOS
----------
- PostgreSQL 14 o superior
- MongoDB 6.0 o superior
- Python 3.9 o superior
- mongosh (MongoDB Shell)


ORDEN DE EJECUCION POSTGRESQL
------------------------------
1. CREATE DATABASE tecnochicharron;
   \c tecnochicharron

2. \i scripts_postgresql/creacion_tablas.sql
3. \i scripts_postgresql/datos_prueba.sql
4. \i scripts_postgresql/triggers.sql
5. \i scripts_postgresql/procedimientos.sql
6. \i scripts_postgresql/consultas.sql


ORDEN DE EJECUCION MONGODB
---------------------------
1. use tecnochicharron_db
2. load("scripts_mongodb/creacion_colecciones.js")
3. load("scripts_mongodb/datos_prueba.js")
4. load("scripts_mongodb/consultas.js")

Para reiniciar: db.dropDatabase()


INTEGRACION PYTHON
------------------
pip install psycopg2-binary pymongo tabulate
python integracion/script_integracion.py


PROBAR TRIGGERS
---------------
-- Aforo:
INSERT INTO ventas (id_asistente, id_tipo_boleta, cantidad, total_pagado, metodo_pago)
VALUES (1, 2, 99999, 0, 'nequi');

-- Auditoria:
UPDATE presentaciones SET estado = 'cancelada' WHERE id_presentacion = 1;
SELECT * FROM auditoria_presentaciones;


PROBAR PROCEDIMIENTO
--------------------
CALL sp_reporte_ventas_dia_escenario(1);
CALL sp_reporte_ventas_dia_escenario(NULL);


PROBAR VISTAS
-------------
SELECT * FROM v_programacion_festival;
SELECT * FROM v_estado_ventas;
SELECT * FROM v_panel_escenarios;

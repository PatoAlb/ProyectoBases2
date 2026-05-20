TECNOCHICHARRON FESTIVAL 2026
MongoDB — Capa Documental
Bases de Datos 2 · Avance 2 · 2026-1
================================================


ARCHIVOS
--------
1. creacion_colecciones.js
2. datos_prueba.js
3. consultas.js


REQUISITOS
----------
- MongoDB 6.0 o superior
- mongosh (MongoDB Shell)


PASOS DE EJECUCIÓN
------------------

PASO 1 — Conectarse al cluster de MongoDB atlas


PASO 2 — Ejecutar el script de creación de colecciones

    use [NOMBRE DE LA BASE DE DATOS]
    load("creacion_colecciones.js")

Este script crea las 4 colecciones con validación de esquema
e índices:
    - setlists
    - riders_tecnicos
    - resenas_publico
    - reportes_incidentes

Debe mostrar al final:
    ✅ Todas las colecciones creadas exitosamente.


PASO 3 — Insertar los datos de prueba

    load("datos_prueba.js")

Inserta 30 documentos en cada colección.
Debe mostrar al final el conteo de cada colección:
    setlists:            30
    riders_tecnicos:     30
    resenas_publico:     30
    reportes_incidentes: 30


PASO 4 — Ejecutar las consultas

    load("consultas.js")

Ejecuta las 3 consultas y muestra los resultados en consola.

También puedes ejecutarlas una por una copiando el bloque
correspondiente directamente en mongosh.

DESCRIPCIÓN DE LAS CONSULTAS:

    Consulta 1: Aggregation pipeline — promedio de calificaciones
                por tipo de reseña (presentacion, escenario,
                festival_general, logistica).

    Consulta 2: Filtrado con proyección — riders técnicos en estado
                pendiente o en_revision, mostrando solo equipos
                obligatorios.

    Consulta 3: Aggregation pipeline completo — reporte ejecutivo
                de incidentes por escenario con índice de criticidad
                calculado (críticos×4 + altos×3 + medios×2 + bajos×1).


NOTAS IMPORTANTES
-----------------
- Los archivos deben estar en el mismo directorio desde donde
  se ejecuta mongosh, o usar la ruta absoluta en load().

- Los campos id_artista_pg, id_contrato_pg, id_presentacion_pg,
  id_escenario_pg y id_asistente_pg son referencias a las tablas
  de PostgreSQL. No son ObjectId de MongoDB.

- Si necesitas volver a ejecutar los scripts desde cero:

    use [NOMBRE DE LA BASE DE DATOS]
    db.dropDatabase()

  Y luego repite desde el PASO 2.

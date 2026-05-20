


db.createCollection("setlists", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_presentacion_pg", "id_artista_pg", "nombre_artistico", "fecha", "escenario", "canciones"],
      properties: {
        id_presentacion_pg: {
          bsonType: "int",
          description: "FK hacia presentaciones en PostgreSQL"
        },
        id_artista_pg: {
          bsonType: "int",
          description: "FK hacia artistas en PostgreSQL"
        },
        nombre_artistico: { bsonType: "string" },
        fecha: { bsonType: "date" },
        escenario: { bsonType: "string" },
        duracion_total_min: { bsonType: "int" },
        canciones: {
          bsonType: "array",
          minItems: 1,
          items: {
            bsonType: "object",
            required: ["orden", "titulo", "duracion_seg"],
            properties: {
              orden:        { bsonType: "int" },
              titulo:       { bsonType: "string" },
              artista_original: { bsonType: "string" },
              duracion_seg: { bsonType: "int" },
              es_original:  { bsonType: "bool" },
              bpm:          { bsonType: "int" },
              key_musical:  { bsonType: "string" }
            }
          }
        },
        notas_dj: { bsonType: "string" }
      }
    }
  }
});
db.setlists.createIndex({ id_presentacion_pg: 1 }, { unique: true });
db.setlists.createIndex({ id_artista_pg: 1 });
db.setlists.createIndex({ fecha: 1 });
print("✓ Colección setlists creada");


db.createCollection("riders_tecnicos", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_artista_pg", "id_contrato_pg", "nombre_artistico", "fecha_evento", "equipos_sonido"],
      properties: {
        id_artista_pg:   { bsonType: "int" },
        id_contrato_pg:  { bsonType: "int" },
        nombre_artistico: { bsonType: "string" },
        fecha_evento:    { bsonType: "date" },
        equipos_sonido: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["item", "cantidad", "especificacion"],
            properties: {
              item:          { bsonType: "string" },
              cantidad:      { bsonType: "int" },
              especificacion: { bsonType: "string" },
              obligatorio:   { bsonType: "bool" }
            }
          }
        },
        equipos_iluminacion: { bsonType: "array" },
        catering: {
          bsonType: "object",
          properties: {
            bebidas:    { bsonType: "array" },
            comidas:    { bsonType: "array" },
            restricciones_dieteticas: { bsonType: "string" }
          }
        },
        hospitalidad: {
          bsonType: "object",
          properties: {
            camerino_privado:  { bsonType: "bool" },
            capacidad_personas: { bsonType: "int" },
            requerimientos_especiales: { bsonType: "string" }
          }
        },
        estado: {
          bsonType: "string",
          enum: ["pendiente", "aprobado", "rechazado", "en_revision"]
        },
        aprobado_por: { bsonType: "string" }
      }
    }
  }
});
db.riders_tecnicos.createIndex({ id_artista_pg: 1 });
db.riders_tecnicos.createIndex({ id_contrato_pg: 1 });
db.riders_tecnicos.createIndex({ estado: 1 });
print("✓ Colección riders_tecnicos creada");


db.createCollection("resenas_publico", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_asistente_pg", "fecha_resena", "calificacion_general", "tipo"],
      properties: {
        id_asistente_pg: { bsonType: "int" },
        nombre_asistente: { bsonType: "string" },
        fecha_resena:    { bsonType: "date" },
        tipo: {
          bsonType: "string",
          enum: ["presentacion", "escenario", "festival_general", "logistica"]
        },
        id_presentacion_pg: { bsonType: "int" },
        id_escenario_pg:    { bsonType: "int" },
        calificacion_general: {
          bsonType: "int",
          minimum: 1,
          maximum: 5
        },
        calificaciones_detalle: {
          bsonType: "object",
          properties: {
            sonido:      { bsonType: "int", minimum: 1, maximum: 5 },
            iluminacion: { bsonType: "int", minimum: 1, maximum: 5 },
            organizacion: { bsonType: "int", minimum: 1, maximum: 5 },
            artista:     { bsonType: "int", minimum: 1, maximum: 5 }
          }
        },
        comentario:  { bsonType: "string" },
        tags:        { bsonType: "array", items: { bsonType: "string" } },
        respuesta_staff: {
          bsonType: "object",
          properties: {
            autor:      { bsonType: "string" },
            mensaje:    { bsonType: "string" },
            fecha:      { bsonType: "date" }
          }
        },
        visible: { bsonType: "bool" }
      }
    }
  }
});
db.resenas_publico.createIndex({ id_asistente_pg: 1 });
db.resenas_publico.createIndex({ tipo: 1, calificacion_general: -1 });
db.resenas_publico.createIndex({ id_presentacion_pg: 1 });
db.resenas_publico.createIndex({ fecha_resena: -1 });
print("✓ Colección resenas_publico creada");


db.createCollection("reportes_incidentes", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_escenario_pg", "tipo_incidente", "severidad", "fecha_hora", "descripcion", "reportado_por"],
      properties: {
        id_escenario_pg: { bsonType: "int" },
        nombre_escenario: { bsonType: "string" },
        tipo_incidente: {
          bsonType: "string",
          enum: ["tecnico", "seguridad", "medico", "logistico", "climatico"]
        },
        severidad: {
          bsonType: "string",
          enum: ["baja", "media", "alta", "critica"]
        },
        fecha_hora:    { bsonType: "date" },
        descripcion:   { bsonType: "string" },
        reportado_por: { bsonType: "string" },
        afectados:     { bsonType: "int" },
        acciones_tomadas: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["hora", "accion", "responsable"],
            properties: {
              hora:        { bsonType: "date" },
              accion:      { bsonType: "string" },
              responsable: { bsonType: "string" },
              resultado:   { bsonType: "string" }
            }
          }
        },
        estado: {
          bsonType: "string",
          enum: ["abierto", "en_proceso", "resuelto", "escalado"]
        },
        resolucion_final: { bsonType: "string" },
        requiere_seguimiento: { bsonType: "bool" }
      }
    }
  }
});
db.reportes_incidentes.createIndex({ id_escenario_pg: 1 });
db.reportes_incidentes.createIndex({ tipo_incidente: 1, severidad: 1 });
db.reportes_incidentes.createIndex({ fecha_hora: -1 });
db.reportes_incidentes.createIndex({ estado: 1 });
print("✓ Colección reportes_incidentes creada");

print("\n✅ Todas las colecciones creadas exitosamente.");



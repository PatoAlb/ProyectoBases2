
print("\n========================================");
print("CONSULTA 1: Promedio de calificaciones por tipo de reseña");
print("========================================");

db.resenas_publico.aggregate([
  { $match: { visible: true } },

  {
    $group: {
      _id: "$tipo",
      promedio_general:      { $avg: "$calificacion_general" },
      promedio_sonido:       { $avg: "$calificaciones_detalle.sonido" },
      promedio_iluminacion:  { $avg: "$calificaciones_detalle.iluminacion" },
      promedio_organizacion: { $avg: "$calificaciones_detalle.organizacion" },
      promedio_artista:      { $avg: "$calificaciones_detalle.artista" },
      total_resenas:         { $sum: 1 }
    }
  },

  {
    $project: {
      tipo: "$_id",
      _id: 0,
      total_resenas: 1,
      promedio_general:      { $round: ["$promedio_general", 2] },
      promedio_sonido:       { $round: ["$promedio_sonido", 2] },
      promedio_iluminacion:  { $round: ["$promedio_iluminacion", 2] },
      promedio_organizacion: { $round: ["$promedio_organizacion", 2] },
      promedio_artista:      { $round: ["$promedio_artista", 2] }
    }
  },

  { $sort: { promedio_general: -1 } }
]).forEach(doc => printjson(doc));



print("\n========================================");
print("CONSULTA 2: Riders pendientes o en revisión con equipos obligatorios");
print("========================================");

db.riders_tecnicos.find(
  {
    estado: { $in: ["pendiente", "en_revision"] }
  },
  {
    nombre_artistico: 1,
    fecha_evento: 1,
    estado: 1,
    "equipos_sonido": {
      $filter: {
        input: "$equipos_sonido",
        as: "equipo",
        cond: { $eq: ["$$equipo.obligatorio", true] }
      }
    },
    hospitalidad: 1,
    _id: 0
  }
).forEach(doc => printjson(doc));



print("\n========================================");
print("CONSULTA 3: Reporte ejecutivo de incidentes por escenario (aggregation pipeline)");
print("========================================");

db.reportes_incidentes.aggregate([
  { $match: {} },

  {
    $group: {
      _id: {
        id_escenario: "$id_escenario_pg",
        nombre:       "$nombre_escenario"
      },
      total_incidentes:    { $sum: 1 },
      incidentes_criticos: {
        $sum: { $cond: [{ $eq: ["$severidad", "critica"] }, 1, 0] }
      },
      incidentes_altos: {
        $sum: { $cond: [{ $eq: ["$severidad", "alta"] }, 1, 0] }
      },
      incidentes_medios: {
        $sum: { $cond: [{ $eq: ["$severidad", "media"] }, 1, 0] }
      },
      incidentes_bajos: {
        $sum: { $cond: [{ $eq: ["$severidad", "baja"] }, 1, 0] }
      },
      tipos_incidente:     { $addToSet: "$tipo_incidente" },
      pendientes:          {
        $sum: { $cond: [{ $ne: ["$estado", "resuelto"] }, 1, 0] }
      },
      requieren_seguimiento: {
        $sum: { $cond: ["$requiere_seguimiento", 1, 0] }
      },
      total_afectados:     { $sum: "$afectados" }
    }
  },

  {
    $project: {
      _id: 0,
      escenario:             "$_id.nombre",
      id_escenario_pg:       "$_id.id_escenario",
      total_incidentes:      1,
      desglose_severidad: {
        criticos: "$incidentes_criticos",
        altos:    "$incidentes_altos",
        medios:   "$incidentes_medios",
        bajos:    "$incidentes_bajos"
      },
      tipos_de_incidente:    "$tipos_incidente",
      pendientes_sin_resolver: "$pendientes",
      requieren_seguimiento: 1,
      total_afectados:       1,
      // Índice de criticidad: críticos×4 + altos×3 + medios×2 + bajos×1
      indice_criticidad: {
        $add: [
          { $multiply: ["$incidentes_criticos", 4] },
          { $multiply: ["$incidentes_altos", 3] },
          { $multiply: ["$incidentes_medios", 2] },
          { $multiply: ["$incidentes_bajos", 1] }
        ]
      }
    }
  },

  // Etapa 4: ordenar por índice de criticidad descendente
  { $sort: { indice_criticidad: -1 } }
]).forEach(doc => printjson(doc));

print("\n✅ Consultas ejecutadas exitosamente.");

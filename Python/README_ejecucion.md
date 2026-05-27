# Integración — Tecnochicharron Festival 2026


## Requisitos

- Python 3.9 o superior
- PostgreSQL corriendo con `neondb` con los scripts cargados
- MongoDB corriendo con `tecnochicharron` cargada

## Instalación de dependencias

```bash
pip install psycopg2-binary pymongo flask tabulate
```

---

## Versión Web — Dashboard Flask

### Configuración

Editar en `app.py`:

```python
PG_CONFIG = {
    "host":     "ep-xxxxx.us-east-2.aws.neon.tech",
    "port":     5432,
    "dbname":   "neondb",
    "user":     "neondb_owner",
    "password": "TU_PASSWORD",   # <-- cambiar
}
MG_URI = "mongodb+srv://usuario:password@cluster0.xxxxx.mongodb.net/"
MG_DB  = "Tecnochicharron"

```

### Ejecución

```bash
python app.py
```

Abrir en el navegador: **http://localhost:5000**

### Funcionalidades del dashboard

- **Tab Caso 1**: selecciona cualquier artista del festival y muestra
  sus datos de contrato (PostgreSQL) + setlist completo con BPM,
  key musical y notas del DJ (MongoDB) en una sola vista.

- **Tab Caso 2**: selecciona cualquier escenario y muestra el staff
  activo y programación (PostgreSQL) + incidentes con línea de tiempo
  de acciones y reseñas del público (MongoDB).

---

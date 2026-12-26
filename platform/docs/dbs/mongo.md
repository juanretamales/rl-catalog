# MongoDB 8 - Guía de Configuración e Integración

Este documento detalla la infraestructura, credenciales, bases de datos de prueba y parámetros de integración para conectar **RL Catalog** y **RL Probe** con el servidor **MongoDB 8** desplegado en Docker.

---

## 1. Topología e Infraestructura

| Parámetro | Valor |
| :--- | :--- |
| **Servidor Host** | `192.168.100.33` (`jpserver`) |
| **Motor de Ejecución** | Docker Engine 28.5.0 en Ubuntu 24.04 LTS |
| **Nombre del Contenedor** | `mongodb-server` |
| **Imagen Docker** | `mongo:8` (MongoDB 8.0) |
| **Puerto Listener** | `27017` (Expuesto y accesible vía LAN) |
| **Base de Autenticación** | `admin` |
| **Volumen de Persistencia**| `mongodb_data` (montado en `/data/db`) |
| **Política de Reinicio** | `unless-stopped` |

---

## 2. Usuarios y Credenciales

### A. Usuario para el Catálogo (RL Catalog / Probe)
Usuario con mínimos privilegios administrativos y lectura global sobre metadatos y colecciones, diseñado para crawling de esquemas NoSQL y recolección de estadísticas:

* **Usuario:** `rl_catalog`
* **Contraseña:** `RLCatalog2026!`
* **Auth Database:** `admin`
* **Cadena de Conexión Estándar:**
  ```text
  mongodb://rl_catalog:RLCatalog2026!@192.168.100.33:27017/?authSource=admin
  ```
* **Roles otorgados:**
  - `readAnyDatabase`: Permite inspeccionar y leer documentos de cualquier base de datos y colección (incluyendo las 9 bases de muestra y futuras bases de datos de negocio).
  - `clusterMonitor`: Provee acceso a `db.adminCommand({listDatabases: 1})`, métricas del motor y monitoreo de estado.

### B. Usuario Administrativo (Root)
* **Usuario:** `admin`
* **Contraseña:** `MongoAdmin2026!`
* **Auth Database:** `admin`
* **Rol:** `root`

---

## 3. Sample Datasets Oficiales de MongoDB Atlas

Se restauraron las 9 bases de datos de prueba de MongoDB Atlas (total: **425,367 documentos**):

| Base de Datos | Colecciones | Cantidad Documentos | Descripción |
| :--- | :--- | :--- | :--- |
| `sample_airbnb` | `listingsAndReviews` | 5,555 | Alojamientos, amenidades, reseñas y coordenadas geográficas (GeoJSON). |
| `sample_analytics` | `customers`, `accounts`, `transactions` | 3,992 | Servicios financieros, clientes y transacciones monetarias. |
| `sample_geospatial` | `shipwrecks` | 11,095 | Coordenadas e información de naufragios marítimos con índice `2dsphere`. |
| `sample_guides` | `planets` | 8 | Guías informativas sobre los planetas del sistema solar. |
| `sample_mflix` | `movies`, `comments`, `sessions`, `users`, `embedded_movies`, `theaters` | 67,661 | Catálogo completo de películas, críticas cinematográficas y cines. |
| `sample_restaurants`| `neighborhoods`, `restaurants` | 25,554 | Inspecciones de sanidad, barrios y restaurantes de Nueva York. |
| `sample_supplies` | `sales` | 5,000 | Ventas de artículos de oficina con cupones y satisfacción de clientes. |
| `sample_training` | `grades`, `routes`, `zips`, `trips`, `posts`, `inspections`, `companies` | 296,502 | Dataset educativo diverso con rutas de vuelo, calificaciones e inspecciones. |
| `sample_weatherdata`| `data` | 10,000 | Métricas meteorológicas históricas por estación y fecha. |

---

## 4. Configuración en RL Catalog

### A. Registro como DataSource
Cada base de datos de MongoDB puede catalogarse en `/panel/datasources/`:

1. **Código sugerido:** `DS-MONGO-MFLIX` (o `DS-MONGO-AIRBNB`, etc.).
2. **Nombre:** `MongoDB Atlas - Mflix Movies`
3. **Tipo:** Genérico o NoSQL (`generic` / `sql`).
4. **Metadata:**
   ```json
   {
     "metadata_version": 1,
     "database_name": "sample_mflix",
     "schema_default": "movies"
   }
   ```

### B. Vinculación con RL Probe (`DataSourceProbeLink`)
* **Probe Node:** Nodo Probe activo en la red.
* **Probe Target:** `mongo-sample-mflix` (o el target correspondiente en `config.yaml`).
* **Health Check:** Habilitado (`True`).

---

## 5. Configuración en RL Probe (`config.yaml`)

```yaml
probe:
  id: "probe-local-network"

targets:
  - id: "mongo-sample-mflix"
    name: "MongoDB Sample Mflix"
    type: "mongodb"
    host: "192.168.100.33"
    port: 27017
    database: "sample_mflix"
    user: "rl_catalog"
    password_env: "MONGO_CATALOG_PASSWORD" # Variable local con RLCatalog2026!
    options:
      auth_source: "admin"
      connect_timeout: 10
      max_pool_size: 10
```

---

## 6. Verificación y Diagnóstico Rápido

### Conectar vía `mongosh` desde el servidor host:
```bash
docker exec -it mongodb-server mongosh -u rl_catalog -p 'RLCatalog2026!' --authenticationDatabase admin
```

### Consultar recuento de una colección de muestra:
```javascript
use sample_mflix;
db.movies.countDocuments();
```

### Probar conectividad desde PowerShell (LAN):
```powershell
Test-NetConnection -ComputerName 192.168.100.33 -Port 27017
```

### Reiniciar el contenedor:
```bash
ssh jretamales@192.168.100.33 "docker restart mongodb-server"
```

# MySQL 8.0 - Guía de Configuración e Integración (Sakila DB)

Este documento detalla la infraestructura, credenciales, base de datos de ejemplo y parámetros de integración para conectar **RL Catalog** y **RL Probe** con el servidor **MySQL 8.0** desplegado en Docker.

---

## 1. Topología e Infraestructura

| Parámetro | Valor |
| :--- | :--- |
| **Servidor Host** | `192.168.100.33` (`jpserver`) |
| **Motor de Ejecución** | Docker Engine 28.5.0 en Ubuntu 24.04 LTS |
| **Nombre del Contenedor** | `mysql-server` |
| **Imagen Docker** | `mysql:8.0` |
| **Puerto Listener** | `3306` (Expuesto y accesible vía LAN) |
| **Juego de Caracteres** | `utf8mb4` (Collation `utf8mb4_unicode_ci`) |
| **Volumen de Persistencia**| `mysql_data` (montado en `/var/lib/mysql`) |
| **Política de Reinicio** | `unless-stopped` |

---

## 2. Usuarios y Credenciales

### A. Usuario para el Catálogo (RL Catalog / Probe)
Usuario con mínimos privilegios administrativos y acceso de lectura transversal a tablas, vistas y estado de procesos, diseñado para crawling de esquemas, linaje y perfilado de datos:

* **Usuario:** `rl_catalog`
* **Host Permitido:** `%` (Cualquier host de la red)
* **Contraseña:** `RLCatalog2026!`
* **Base de Datos Principal:** `sakila`
* **Cadena de Conexión JDBC:**
  ```text
  jdbc:mysql://192.168.100.33:3306/sakila?useSSL=false&allowPublicKeyRetrieval=true
  ```
* **Cadena de Conexión Python (PyMySQL / SQLAlchemy):**
  ```text
  mysql+pymysql://rl_catalog:RLCatalog2026!@192.168.100.33:3306/sakila
  ```
* **Privilegios otorgados:**
  - `SELECT`: Lectura sobre todas las tablas de cualquier esquema (`*.*`).
  - `SHOW VIEW`: Inspección de definiciones de vistas SQL.
  - `PROCESS`: Monitoreo del estado de conexiones y servidor para health checks.

### B. Usuario Administrativo (Root)
* **Usuario:** `root`
* **Contraseña:** `MySQLAdmin2026!`

---

## 3. Base de Datos de Ejemplo Oficial (Sakila)

Se instaló el esquema y conjunto de datos oficial de **Sakila** proveído por MySQL (`sakila-schema.sql` y `sakila-data.sql`):

| Objeto / Métrica | Valor | Descripción |
| :--- | :--- | :--- |
| **Base de Datos** | `sakila` | Modelo de negocio de tienda de alquiler de películas DVD |
| **Películas (`film`)** | **1,000** | Títulos, descripciones, categorías, tarifas y duraciones |
| **Actores (`actor`)** | **200** | Catálogo de actores y actrices |
| **Clientes (`customer`)** | **599** | Clientes activos con direcciones y tiendas asignadas |
| **Alquileres (`rental`)** | **16,044** | Transacciones históricas de alquiler |
| **Pagos (`payment`)** | **16,044** | Cobros asociados a alquileres |
| **Inventario (`inventory`)**| **4,581** | Ejemplares en stock por tienda |
| **Vistas Analíticas** | 7 vistas | `actor_info`, `customer_list`, `film_list`, `nicer_but_slower_film_list`, `sales_by_film_category`, `sales_by_store`, `staff_list` |

---

## 4. Configuración en RL Catalog

### A. Registro como DataSource
Para registrar la base de datos `sakila` en el catálogo (`/panel/datasources/`):

1. **Código sugerido:** `DS-MYSQL-SAKILA-01`
2. **Nombre:** `MySQL - Sakila DVD Rental`
3. **Tipo de DataSource (`data_source_type`):** `sql`
4. **Metadata Estructural (`metadata` JSON):**
   ```json
   {
     "metadata_version": 1,
     "database_name": "sakila",
     "schema_default": "sakila"
   }
   ```

### B. Vinculación con RL Probe (`DataSourceProbeLink`)
* **Probe Node:** Seleccionar el nodo Probe registrado (`RLProbeNode`).
* **Probe Target:** `mysql-sakila`.
* **Health Check Habilitado:** `True`.

---

## 5. Configuración en RL Probe (`config.yaml`)

```yaml
probe:
  id: "probe-local-network"

targets:
  - id: "mysql-sakila"
    name: "MySQL 8.0 - Sakila DB"
    type: "mysql"
    host: "192.168.100.33"
    port: 3306
    database: "sakila"
    user: "rl_catalog"
    password_env: "MYSQL_CATALOG_PASSWORD" # Variable local con RLCatalog2026!
    options:
      connect_timeout: 10
      max_open_conns: 5
```

---

## 6. Verificación y Diagnóstico Rápido

### Conectar vía cliente mysql desde el contenedor:
```bash
docker exec -it mysql-server mysql -u rl_catalog -p'RLCatalog2026!' sakila
```

### Probar consulta SQL:
```sql
SELECT title, release_year, rental_rate FROM film LIMIT 5;
```

### Probar puerto desde PowerShell (LAN):
```powershell
Test-NetConnection -ComputerName 192.168.100.33 -Port 3306
```

### Reiniciar el contenedor:
```bash
ssh jretamales@192.168.100.33 "docker restart mysql-server"
```
*(Los datos persisten en el volumen `mysql_data`)*.

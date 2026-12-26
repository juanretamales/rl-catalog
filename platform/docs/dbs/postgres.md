# PostgreSQL 16 - Guía de Configuración e Integración (Pagila DB)

Este documento detalla la infraestructura, credenciales, base de datos de ejemplo y parámetros de integración para conectar **RL Catalog** y **RL Probe** con la instancia dedicada de **PostgreSQL 16** desplegada en Docker sobre un puerto alternativo.

---

## 1. Topología e Infraestructura

| Parámetro | Valor |
| :--- | :--- |
| **Servidor Host** | `192.168.100.33` (`jpserver`) |
| **Motor de Ejecución** | Docker Engine 28.5.0 en Ubuntu 24.04 LTS |
| **Nombre del Contenedor** | `postgres-pagila` |
| **Imagen Docker** | `postgres:16` |
| **Puerto Listener** | **`5435`** *(Expuesto en el host hacia el 5432 del contenedor, accesible vía LAN)* |
| **Base de Datos Principal**| `pagila` |
| **Volumen de Persistencia**| `postgres_pagila_data` (montado en `/var/lib/postgresql/data`) |
| **Política de Reinicio** | `unless-stopped` |

---

## 2. Usuarios y Credenciales

### A. Usuario para el Catálogo (RL Catalog / Probe)
Usuario con mínimos privilegios administrativos y lectura global de tablas y vistas en PostgreSQL (utilizando el rol nativo `pg_read_all_data`), diseñado para crawling de esquemas, linaje y perfilado de datos sin privilegios de superusuario:

* **Usuario:** `rl_catalog`
* **Contraseña:** `RLCatalog2026!`
* **Base de Datos:** `pagila`
* **Cadena de Conexión Estándar (psycopg / SQLAlchemy):**
  ```text
  postgresql://rl_catalog:RLCatalog2026!@192.168.100.33:5435/pagila
  ```
* **Cadena JDBC:**
  ```text
  jdbc:postgresql://192.168.100.33:5435/pagila
  ```
* **Privilegios otorgados:**
  - `CONNECT ON DATABASE pagila`
  - `USAGE ON SCHEMA public`
  - `SELECT ON ALL TABLES IN SCHEMA public`
  - `ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO rl_catalog`
  - `GRANT pg_read_all_data TO rl_catalog` (rol estándar de PostgreSQL 14+ para lectura transversal de datos y secuencias)

### B. Usuario Administrativo (Superuser)
* **Usuario:** `postgres`
* **Contraseña:** `PostgresAdmin2026!`

---

## 3. Base de Datos de Ejemplo Oficial (Pagila)

Se instaló el esquema y conjunto de datos oficial de **Pagila v3.1.0** (la versión estándar para PostgreSQL del modelo DVD rental de Sakila):

| Objeto / Métrica | Valor | Descripción |
| :--- | :--- | :--- |
| **Base de Datos** | `pagila` | Modelo transaccional y relacional de tienda de videos |
| **Películas (`film`)** | **1,000** | Títulos, duraciones, tarifas, categorías e índices de texto (`fulltext tsvector`) |
| **Actores (`actor`)** | **200** | Catálogo de actores |
| **Clientes (`customer`)** | **599** | Clientes activos |
| **Alquileres (`rental`)** | **16,044** | Transacciones de alquiler |
| **Pagos (`payment`)** | **16,049** | Cobros (incluye particionado por rango mensual `payment_p2022_*`) |
| **Inventario (`inventory`)**| **4,581** | Copias de películas en inventario por tienda |
| **Vistas y MVs** | 8 | Vistas estándar y Vistas Materializadas (`nicer_but_slower_film_list`, `sales_by_film_category`, etc.) |

---

## 4. Configuración en RL Catalog

### A. Registro como DataSource
Para registrar la base de datos `pagila` en el catálogo (`/panel/datasources/`):

1. **Código sugerido:** `DS-PG-PAGILA-01`
2. **Nombre:** `PostgreSQL - Pagila DVD Rental`
3. **Tipo de DataSource (`data_source_type`):** Seleccionar `postgresql` (código `postgresql`).
4. **Metadata Estructural (`metadata` JSON):**
   El handler `PostgreSQLDataSourceHandler` valida el siguiente esquema:
   ```json
   {
     "metadata_version": 1,
     "database_name": "pagila",
     "schema_default": "public"
   }
   ```

### B. Vinculación con RL Probe (`DataSourceProbeLink`)
* **DataSource:** `PostgreSQL - Pagila DVD Rental`
* **Probe Node:** Seleccionar el nodo Probe correspondiente (`RLProbeNode`).
* **Probe Target:** `postgres-pagila`
* **Health Check Habilitado:** `True`.

---

## 5. Configuración en RL Probe (`config.yaml`)

```yaml
probe:
  id: "probe-local-network"

targets:
  - id: "postgres-pagila"
    name: "PostgreSQL 16 - Pagila DB"
    type: "postgresql"
    host: "192.168.100.33"
    port: 5435
    database: "pagila"
    user: "rl_catalog"
    password_env: "POSTGRES_CATALOG_PASSWORD" # Variable local con RLCatalog2026!
    options:
      schema: "public"
      connect_timeout: 10
      max_open_conns: 5
```

---

## 6. Verificación y Diagnóstico Rápido

### Conectar vía `psql` desde el contenedor:
```bash
docker exec -it postgres-pagila psql -U rl_catalog -d pagila
```

### Probar consulta SQL de verificación:
```sql
SELECT title, release_year, rental_rate FROM film LIMIT 5;
```

### Probar puerto 5435 desde PowerShell (LAN):
```powershell
Test-NetConnection -ComputerName 192.168.100.33 -Port 5435
```

### Reiniciar el contenedor:
```bash
ssh jretamales@192.168.100.33 "docker restart postgres-pagila"
```
*(Los datos y configuraciones persisten en el volumen `postgres_pagila_data`)*.

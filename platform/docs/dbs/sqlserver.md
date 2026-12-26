# Microsoft SQL Server 2022 - Guía de Configuración e Integración

Este documento detalla la infraestructura, credenciales, bases de datos oficiales de ejemplo (**AdventureWorks** y **AdventureWorksDW**) y parámetros de integración para conectar **RL Catalog** y **RL Probe** con la instancia de **SQL Server 2022** desplegada en Docker.

---

## 1. Topología e Infraestructura

```text
SQL Server (192.168.100.33:1433)
├── AdventureWorks    (OLTP / Modelo Transaccional)
└── AdventureWorksDW  (Data Warehouse / Modelo Dimensional)
```

| Parámetro | Valor |
| :--- | :--- |
| **Servidor Host** | `192.168.100.33` (`jpserver`) |
| **Motor de Ejecución** | Docker Engine 28.5.0 en Ubuntu 24.04 LTS |
| **Nombre del Contenedor** | `sqlserver-2022` |
| **Imagen Docker** | `mcr.microsoft.com/mssql/server:2022-latest` (SQL Server 2022 CU27) |
| **Puerto Listener** | `1433` (Expuesto y accesible vía LAN) |
| **Edición** | Developer Edition |
| **Volumen de Persistencia**| `mssql_data` (montado en `/var/opt/mssql`) |
| **Política de Reinicio** | `unless-stopped` |

---

## 2. Usuarios y Credenciales

### A. Usuario para el Catálogo (RL Catalog / Probe)
Usuario con mínimos privilegios administrativos y lectura global de metadatos y datos en ambas bases:

* **Usuario:** `rl_catalog`
* **Contraseña:** `RLCatalog2026!`
* **Cadenas de Conexión:**
  - **AdventureWorks (JDBC):**  
    `jdbc:sqlserver://192.168.100.33:1433;databaseName=AdventureWorks;encrypt=true;trustServerCertificate=true`
  - **AdventureWorksDW (JDBC):**  
    `jdbc:sqlserver://192.168.100.33:1433;databaseName=AdventureWorksDW;encrypt=true;trustServerCertificate=true`
  - **Python (PyMSSQL / SQLAlchemy):**  
    `mssql+pymssql://rl_catalog:RLCatalog2026!@192.168.100.33:1433/AdventureWorks`
* **Permisos a nivel de Servidor:**
  - `GRANT VIEW ANY DATABASE TO rl_catalog;` (Descubrimiento y listado de bases de datos)
  - `GRANT VIEW ANY DEFINITION TO rl_catalog;` (Lectura de definiciones DDL, vistas y funciones)
  - `GRANT CONNECT ANY DATABASE TO rl_catalog;` (Acceso de conexión a las bases del servidor)
* **Permisos a nivel de Base de Datos:**
  - Rol `db_datareader` asignado en `AdventureWorks`
  - Rol `db_datareader` asignado en `AdventureWorksDW`

### B. Usuario Administrativo (SA)
* **Usuario:** `sa`
* **Contraseña:** `SqlServerAdmin2026!`

---

## 3. Bases de Datos Oficiales Instaladas

### A. `AdventureWorks` (OLTP)
Base de datos relacional orientada a operaciones de negocio y fabricación (bicicletas y componentes):
* **Tablas:** 71 tablas distribuidas en múltiples esquemas:
  - `Sales` (`SalesOrderHeader`: 31,465 filas, `SalesOrderDetail`, `Customer`)
  - `Person` (`Person`: 19,972 filas, `Address`, `EmailAddress`)
  - `Production` (`Product`, `WorkOrder`, `BillOfMaterials`)
  - `Purchasing` (`PurchaseOrderHeader`, `Vendor`)
  - `HumanResources` (`Employee`, `Department`)
* **Vistas:** Vistas operativas y reportes.

### B. `AdventureWorksDW` (Data Warehouse)
Esquema en estrella y copo de nieve para analítica y Business Intelligence:
* **Tablas:** 31 tablas de dimensiones y hechos:
  - `FactInternetSales`: 60,398 filas
  - `FactResellerSales`: 60,855 filas
  - `DimCustomer`: 18,484 filas
  - `DimProduct`: 606 filas
  - `DimDate`: Calendario y jerarquías temporales
  - `DimGeography`, `DimSalesTerritory`, `DimPromotion`

---

## 4. Configuración en RL Catalog

Cada base de datos se puede registrar de forma independiente como un `DataSource` en `/panel/datasources/`:

### 1. DataSource: `AdventureWorks`
* **Código:** `DS-MSSQL-AW-OLTP`
* **Nombre:** `SQL Server - AdventureWorks OLTP`
* **Tipo:** `sql`
* **Metadata Estructural (`metadata` JSON):**
  ```json
  {
    "metadata_version": 1,
    "database_name": "AdventureWorks",
    "schema_default": "Sales"
  }
  ```

### 2. DataSource: `AdventureWorksDW`
* **Código:** `DS-MSSQL-AWDW-ANALYTICS`
* **Nombre:** `SQL Server - AdventureWorksDW Analytics`
* **Tipo:** `sql`
* **Metadata Estructural (`metadata` JSON):**
  ```json
  {
    "metadata_version": 1,
    "database_name": "AdventureWorksDW",
    "schema_default": "dbo"
  }
  ```

---

## 5. Configuración en RL Probe (`config.yaml`)

```yaml
probe:
  id: "probe-local-network"

targets:
  - id: "mssql-adventureworks"
    name: "SQL Server 2022 - AdventureWorks"
    type: "mssql"
    host: "192.168.100.33"
    port: 1433
    database: "AdventureWorks"
    user: "rl_catalog"
    password_env: "MSSQL_CATALOG_PASSWORD" # Variable local con RLCatalog2026!
    options:
      encrypt: true
      trust_server_certificate: true
      connect_timeout: 10

  - id: "mssql-adventureworks-dw"
    name: "SQL Server 2022 - AdventureWorksDW"
    type: "mssql"
    host: "192.168.100.33"
    port: 1433
    database: "AdventureWorksDW"
    user: "rl_catalog"
    password_env: "MSSQL_CATALOG_PASSWORD"
    options:
      encrypt: true
      trust_server_certificate: true
      connect_timeout: 10
```

---

## 6. Verificación y Diagnóstico Rápido

### Conectar vía `sqlcmd` desde el contenedor:
```bash
docker exec -it sqlserver-2022 /opt/mssql-tools18/bin/sqlcmd -S localhost -U rl_catalog -P 'RLCatalog2026!' -C -d AdventureWorks
```

### Probar consulta SQL de verificación:
```sql
SELECT TOP 5 Name, ProductNumber, ListPrice FROM Production.Product;
GO
```

### Probar puerto 1433 desde PowerShell (LAN):
```powershell
Test-NetConnection -ComputerName 192.168.100.33 -Port 1433
```

### Reiniciar el contenedor:
```bash
ssh jretamales@192.168.100.33 "docker restart sqlserver-2022"
```
*(Los datos y configuraciones persisten en el volumen `mssql_data`)*.

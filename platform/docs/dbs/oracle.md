# Oracle Database 21c XE - Guía de Configuración e Integración

Este documento centraliza toda la información técnica, credenciales, topología y parámetros necesarios para conectar **RL Catalog** y **RL Probe** con la instancia de **Oracle Database 21c Express Edition (XE)** desplegada en el entorno de desarrollo/pruebas.

---

## 1. Topología e Infraestructura

| Componente | Detalle |
| :--- | :--- |
| **Servidor Host** | `192.168.100.33` (`jpserver`) |
| **Motor de Ejecución** | Docker Engine 28.5.0 en Ubuntu 24.04 LTS |
| **Nombre del Contenedor** | `oracle-xe-21c` |
| **Imagen Docker** | `container-registry.oracle.com/database/express:21.3.0-xe` |
| **Puerto TNS (Listener)** | `1521` (Expuesto y accesible vía LAN) |
| **Puerto Oracle EM Express**| `5500` (`https://192.168.100.33:5500/em`) |
| **CDB / SID** | `XE` |
| **PDB (Servicio Principal)**| `XEPDB1` |
| **Juego de Caracteres** | `AL32UTF8` |
| **Volumen de Datos** | `oracle_xe_data` (montado en `/opt/oracle/oradata`) |
| **Política de Reinicio** | `unless-stopped` |

---

## 2. Usuarios y Credenciales

### A. Usuario para el Catálogo (RL Catalog / Probe)
Usuario técnico con mínimos privilegios administrativos y máximos privilegios de lectura/metadatos, diseñado para crawling, profiling y health checks sin exponer credenciales DBA.

* **Usuario:** `RL_CATALOG`
* **Contraseña:** `RLCatalog2026!`
* **Base de Datos / Service Name:** `XEPDB1`
* **Cadena Easy Connect:** `RL_CATALOG/RLCatalog2026!@192.168.100.33:1521/XEPDB1`
* **Cadena JDBC Thin:** `jdbc:oracle:thin:@//192.168.100.33:1521/XEPDB1`
* **Privilegios otorgados:**
  - `CREATE SESSION` (Conexión)
  - `SELECT_CATALOG_ROLE` (Acceso al diccionario de datos Oracle)
  - `SELECT ANY DICTIONARY` (Lectura de vistas `DBA_*`, `ALL_*`, constraints, índices y tipos)
  - `SELECT ANY TABLE` (Lectura de datos para profiling y muestreo de tablas en cualquier esquema)

### B. Esquema de Negocio (`Sales History` - SH)
Esquema analítico estándar cargado desde el repositorio oficial `oracle-samples/db-sample-schemas` (`tag v21.1`).

* **Esquema:** `SH`
* **Contraseña:** `OracleXE2026_Secure`
* **PDB:** `XEPDB1`
* **Tablas y volúmenes cargados:**
  - `SH.SALES`: ~918,843 filas (Tabla de hechos particionada)
  - `SH.CUSTOMERS`: ~55,500 filas (Dimensión de clientes)
  - `SH.COSTS`: ~82,112 filas (Tabla de hechos particionada de costos)
  - `SH.TIMES`: ~1,826 filas (Dimensión de tiempo)
  - `SH.PROMOTIONS`: ~503 filas (Dimensión de promociones)
  - `SH.PRODUCTS`: ~72 filas (Dimensión de productos con jerarquías)
  - `SH.COUNTRIES`: ~23 filas (Dimensión de países)
  - `SH.CHANNELS`: ~5 filas (Dimensión de canales de venta)
  - `SH.SUPPLEMENTARY_DEMOGRAPHICS`: ~4,500 filas
  - Vistas materializadas analíticas: `CAL_MONTH_SALES_MV`, `FWEEK_PSCAT_SALES_MV`

### C. Cuentas Administrativas del Motor
* **Usuarios:** `SYS`, `SYSTEM`, `PDBADMIN`
* **Contraseña:** `OracleXE2026_Secure!`
* **Conexión SYSDBA:** `sys/OracleXE2026_Secure!@192.168.100.33:1521/XEPDB1 as sysdba`

---

## 3. Configuración en RL Catalog

### A. Creación del DataSource en el Panel
Para catalogar este activo dentro de RL Catalog (`/panel/datasources/`):

1. **Código:** `DS-ORA-SH-01`
2. **Nombre:** `Oracle XE - Sales History (SH)`
3. **Tipo de DataSource (`data_source_type`):** Seleccionar `oracle` (código `oracle`).
4. **Estado:** `PUBLISHED` (o `DRAFT` según requerimiento).
5. **Metadata Estructural (`metadata` JSON):**
   El handler `OracleDataSourceHandler` (que hereda de `SQLDataSourceHandler`) valida el siguiente esquema:
   ```json
   {
     "metadata_version": 1,
     "database_name": "XEPDB1",
     "schema_default": "SH"
   }
   ```

### B. Vinculación con RL Probe (`DataSourceProbeLink`)
Si el activo será monitoreado o inspeccionado mediante un nodo Probe:
* **DataSource:** `Oracle XE - Sales History (SH)`
* **Probe Node:** Seleccionar el nodo Probe registrado (`RLProbeNode`).
* **Probe Target:** `oracle-xe-sh` (debe coincidir con el target definido en el `config.yaml` del probe).
* **Health Check Habilitado:** `True`.

---

## 4. Configuración en RL Probe (`config.yaml`)

En el servidor donde se ejecute el binario de **RL Probe** (ej. en `192.168.100.33` o en un host con acceso de red a este):

```yaml
probe:
  id: "probe-local-network"

targets:
  - id: "oracle-xe-sh"
    name: "Oracle XE 21c - Sales History"
    type: "oracle"
    host: "192.168.100.33"
    port: 1521
    service_name: "XEPDB1"
    user: "RL_CATALOG"
    password_env: "ORACLE_CATALOG_PASSWORD" # Variable local con RLCatalog2026!
    options:
      schema: "SH"
      connect_timeout: 10
      max_open_conns: 5
```

---

## 5. Verificación y Diagnóstico Rápido

### Probar conexión SQL desde el servidor host:
```bash
docker exec -i oracle-xe-21c sqlplus -s 'RL_CATALOG/RLCatalog2026!@localhost:1521/XEPDB1' << 'EOF'
SELECT count(*) FROM sh.sales;
EXIT;
EOF
```

### Probar listener desde PowerShell en la máquina local:
```powershell
Test-NetConnection -ComputerName 192.168.100.33 -Port 1521
```

### Reiniciar el contenedor en caso de reinicio del servidor físico:
```bash
ssh jretamales@192.168.100.33 "docker restart oracle-xe-21c"
```
*(Los datos y configuraciones persistirán automáticamente en el volumen `oracle_xe_data`)*.

# OmniCorp Retail & Logistics - Referencia de Datos Mock

Este documento describe la estructura y el caso de uso ficticio inyectado en RL Catalog para propósitos de demostración. **OmniCorp** representa una compañía global con operaciones de retail y logística que utiliza la plataforma para gobernar sus activos de datos.

Este modelo de referencia sirve como guía base por si en el futuro se desea generar o escalar masivamente los datos en el catálogo.

---

## 1. Estructura Organizacional

El modelo organizacional es jerárquico. Representa las distintas unidades de negocio responsables (Data Owners/Stewards) de los activos.

- **OmniCorp Global** (Nivel Raíz - `OMNICORP`)
  - **Tecnología de la Información** (`IT`): Maneja bases de datos core, infraestructura y sistemas de empleados.
  - **Finanzas y Contabilidad** (`FINANCE`): Dueña de datos de pagos, nómina, contabilidad y presupuestos.
  - **Operaciones y Logística** (`OPS`): Maneja el despacho, flota de camiones y cadenas de frío.
  - **Marketing y Ventas** (`MKT`): Gestiona clientes, ecommerce, catálogos públicos y CRM.

---

## 2. Dominios de Datos

Los dominios transversales agrupan conceptualmente la información sin importar de qué departamento provenga.

- **Clientes** (`CUST`): Todo lo relacionado a perfiles de usuarios, historiales y tickets.
- **Cadena de Suministro** (`SUPPLY`): Datos de flotas, geolocalización, despacho y proveedores.
- **Finanzas** (`FIN_DOM`): Facturación, transacciones bancarias, pagos.
- **Catálogo de Productos** (`PROD`): Atributos, imágenes y stock del inventario público.

---

## 3. Gobernanza: Etiquetas y Visibilidad

### Etiquetas (Tags)
Clasifican semánticamente los activos para fácil filtrado y rápido entendimiento visual.
- `PII` (Rojo): Información Personal Identificable (ej: Nombres, Rut).
- `Confidencial` (Amarillo): Uso estrictamente interno.
- `Financiero` (Verde): Datos relacionados a contabilidad y pagos.
- `Logística` (Celeste): Operaciones de la cadena de suministro.
- `Público` (Azul): Datos abiertos sin restricción.

### Niveles de Visibilidad
Controlan la política de acceso base para cada DataSource.
- **Público (`PUB`)**: Visible por todo el mundo, ideal para el catálogo público.
- **Interno (`INT`)**: Solo para personal autenticado, sin restricciones finas adicionales.

---

## 4. Activos de Datos (DataSources)

A continuación, los 5 sistemas inyectados, representativos de la arquitectura real de una compañía:

| Código | Nombre | Tipo | Dominio | Organización | Tags | Visibilidad |
|---|---|---|---|---|---|---|
| `DS-CRM-001` | Salesforce CRM DB Replica | PostgreSQL | Clientes | Marketing y Ventas | PII, Confidencial | Interno |
| `DS-ERP-002` | SAP Finance Data Warehouse | Snowflake | Finanzas | Finanzas y Contabilidad | Financiero, Confidencial | Interno |
| `DS-LOG-003` | Fleet Tracking API | RESTful API | Cadena de Suministro | Operaciones y Logística | Logística | Público |
| `DS-PROD-004` | Global Product Catalog Images | Amazon S3 | Catálogo de Productos | Marketing y Ventas | Público | Público |
| `DS-IT-005` | Active Directory Employee Dump | PostgreSQL | Clientes | Tecnología de la Información | PII | Interno |

---

## 5. Glosario de Negocio

Glosario Oficial: **"Glosario de Negocio OmniCorp" (`GLOS-BIZ`)**

Términos inyectados para estandarizar conceptos transversales:
- **Churn Rate:** Porcentaje de clientes que dejan de comprar en un periodo de 6 meses.
- **Lead Time:** Tiempo que transcurre desde que se emite una orden de compra hasta que llega a la bodega.
- **EBITDA:** Beneficios antes de intereses, impuestos, depreciación y amortización.
- **SKU (Stock Keeping Unit):** Código único asignado a cada producto vendible.

---

## 6. ¿Cómo generar más datos masivos?

Todos estos datos fueron generados a través del script programático `seed_demo_data.py` ubicado en la raíz del proyecto.

Si en el futuro deseas inyectar miles de registros:
1. Abre el archivo `seed_demo_data.py`.
2. Extiende la variable `datasources_data` iterando en un bucle lógico usando la librería estándar o herramientas como `Faker` de Python.
3. Al ejecutar `python seed_demo_data.py` desde tu entorno virtual, los datos entrarán en el catálogo respetando todos los hooks y validaciones de Django de la misma forma que lo haría un usuario en el portal web.

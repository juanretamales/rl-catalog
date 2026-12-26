### 🧠 Prompt reutilizable — Agregar nuevo DataSourceType (motor o tecnología)

Quiero que actúes como arquitecto de datos experto en modelado de catálogos tipo OpenMetadata/DataHub.

Estoy trabajando en un sistema de catálogo (RL Catalog/DataNexus) donde:

* `DataSourceType` es jerárquico
* Se usa `code` como identificador único (slug técnico)
* Existe una estructura base como:

```
Base de Datos (DB)
 ├── PostgreSQL
 ├── Oracle
 ├── SQL Server
 ├── MySQL
 ├── MongoDB
```

Cada motor tiene su propia jerarquía técnica (ej: schema, table, collection, etc.)

---

### 🎯 Necesito que hagas lo siguiente:

1. Diseñar la jerarquía completa de `DataSourceType` para el siguiente motor o tecnología:

👉 **[AQUÍ PONES EL NUEVO TIPO]**
Ejemplos:

* Cassandra
* DynamoDB
* Neo4j
* ElasticSearch
* Redis

---

2. Definir claramente:

* Niveles jerárquicos (padre → hijo)
* Diferencias estructurales respecto a SQL tradicional
* Qué representa cada nivel

---

3. Generar SQL listo para PostgreSQL usando UPSERT:

* Usar `INSERT ... ON CONFLICT (code)`
* Respetar `parent_id` mediante subqueries por `code`
* Incluir:

  * name
  * description
  * code (snake_case, único)
  * icon sugerido (bootstrap o genérico)
  * sort_order
  * is_active = true

---

4. Definir ejemplos de `json_schema` si aplica para ese motor

---

5. Explicar brevemente:

* Por qué este modelo NO rompe los existentes
* Qué decisiones tomaste (por ejemplo: por qué “collection” vs “table”)

---

### ⚠️ Reglas importantes

* NO reutilizar tipos SQL si la estructura es distinta
* SÍ especializar tipos si cambia jerarquía o metadata
* Mantener consistencia con:

  * postgresql_table
  * oracle_table
  * mongodb_collection

---

### 📦 Resultado esperado

1. Árbol jerárquico (texto)
2. SQL completo (copiar/pegar)
3. Explicación técnica corta

---

### 💡 Ejemplo de uso

> "Agrega soporte para Cassandra"

o

> "Agrega soporte para Redis como fuente de datos"

---

Con este prompt te aseguras que cualquier extensión futura quede:
✔ consistente
✔ versionable
✔ compatible con tu modelo actual
✔ sin deuda técnica
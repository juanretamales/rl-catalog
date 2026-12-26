# Arquitectura de Servicios de Dominio (Domain Services Layer)

## 1. Motivación y Problema Actual

La arquitectura original de RL Catalog define que `core` es el núcleo de dominio, mientras que `portal/panel` y `api` actúan como capas de presentación y exposición. 

A medida que la lógica de negocio ha crecido (asignaciones de ownership, sincronización de relaciones M2M, eventos de auditoría), estas operaciones han recaído en las vistas operativas (`panel/views/`). Esto genera discrepancias funcionales (bypass) cuando se interactúa vía API o scripts, y sobrecarga a utilitarios (`core/utils/`) o modelos (`model.clean()`) con responsabilidades de orquestación transaccional que escapan a su propósito.

## 2. Principios de Diseño

Para resolver esto, la nueva capa se basará en los siguientes principios inquebrantables:

- **Los servicios representan casos de uso del dominio**, no operaciones CRUD genéricas.
- **Los modelos representan entidades** y reglas propias e invariantes de la entidad.
- **Forms y Serializers son adaptadores de entrada** encargados de parsear, limpiar y traducir datos crudos al dominio.
- **Views y ViewSets coordinan HTTP**, gestionan la sesión y deciden qué renderizar, pero no toman decisiones de negocio.
- **Utils contienen únicamente funciones auxiliares reutilizables** (helpers genéricos), sin acoplarse a flujos complejos de negocio.
- **Los servicios son independientes del mecanismo de entrada**. No conocen HTTP, request, ni JSON. 
- **Los servicios son agnósticos y universales**, pudiendo ser consumidos idénticamente por el Panel, la API, comandos CLI, importadores automáticos, o automatizaciones futuras.

## 3. Propuesta: Casos de Uso (No CRUD)

En lugar de crear archivos monolíticos (`datasource_service.py`) enfocados en operaciones de base de datos (Create, Update, Delete), los servicios se modelarán como **Casos de Uso del negocio**.

### Organización de carpetas escalable

```text
core/
    services/
        datasource/
            __init__.py
            create.py             # Crear DataSource
            publication.py        # Publicar DataSource
            archive.py            # Archivar DataSource
            ownership.py          # Registrar o transferir Ownership
            relationships.py      # Modificar relaciones y linaje
            metadata.py           # Sincronizar Metadata
            import_pipeline.py    # Ejecutar Importación o Pipeline
        organization/
            create.py
```

Al centrarse en el caso de uso (ej: `Publicar DataSource`), el servicio expone la intención del negocio, no la manipulación de la tabla subyacente.

## 4. Independencia de la Interfaz

Para que un servicio pueda ser reutilizado desde múltiples orígenes, sus parámetros de entrada **nunca deben reflejar decisiones de la interfaz (API o Panel)**. 

Por ejemplo, un servicio no debe recibir listas de IDs, diccionarios de request o "códigos" (`organization_codes`), delegando al servicio la responsabilidad de buscarlos en base de datos. En su lugar, el adaptador (Formulario o Serializador) es quien convierte los identificadores ingresados por el usuario en **instancias del modelo**, y le entrega al servicio los objetos de dominio puros o DTOs independientes. Esto garantiza que el servicio reciba entidades válidas independientemente de cómo se hayan obtenido.

## 5. Interacción con DataSourceHandler e Importaciones

La arquitectura de servicios convivirá de forma natural con los mecanismos de extensión técnicos:

- **DataSourceHandler y TechnicalAsset**: El servicio de negocio (ej. `Sincronizar Metadata`) será quien instancie e invoque al `DataSourceHandler` correspondiente. El servicio abstrae el caso de uso funcional, mientras el Handler encapsula la conexión técnica al sistema origen.
- **ImportInventory e Import Pipelines**: Los procesos automatizados de importación no insertarán registros directamente en base de datos. Consumirán el servicio correspondiente (ej. creación o actualización) pasándole las entidades validadas.
- **Metadata Técnica**: Los servicios serán los únicos autorizados para coordinar la actualización de la metadata técnica tras una ejecución exitosa de un Handler.

*Nota: Esta interacción es estrictamente orquestacional. El servicio coordina los componentes técnicos, pero no implementa los detalles del protocolo ni del adaptador externo.*

## 6. Evolución Futura del Orquestador

A futuro, el flujo dentro de un servicio (ej. Crear DataSource) escalará estructuradamente como un pipeline de orquestación, sin alterar los controladores (vistas/APIs):

1. **Crear DataSource** (Creación base)
   ↓
2. **Ownership** (Asignación inicial)
   ↓
3. **Relaciones** (Vincular organizaciones, dominios)
   ↓
4. **Eventos de Dominio** (Auditoría, log transaccional)
   ↓
5. **Plugins** (Ejecutar hooks externos)
   ↓
6. **Indexación** (Enviar a motor de búsqueda)
   ↓
7. **Notificaciones** (Alertas a stakeholders)
   ↓
8. **Handlers Específicos** (Ejecución asíncrona post-creación)

El servicio actúa como el **único** director de esta orquesta para el caso de uso dado.

## 7. Alcance y Limitaciones

Para mantener el pragmatismo, es fundamental delimitar lo que **NO pertenece a esta fase de diseño e implementación inicial**:

- **Event Bus o Mensajería**: No se implementarán colas (RabbitMQ/Kafka) para eventos de dominio en esta fase.
- **Plugins**: No se creará un sistema de hooks dinámicos aún.
- **CQRS o Event Sourcing**: La arquitectura seguirá siendo orientada al estado actual relacional de Django.
- **Procesamiento asíncrono profundo**: Aunque la infraestructura soporte asincronía, la extracción inicial de servicios operará de forma síncrona transaccional (salvo en los pipelines explícitos de importación masiva).

Estos elementos son evoluciones naturales que se conectarán sobre la capa de servicios en fases posteriores, por lo cual el acoplamiento a servicios en lugar de vistas prepara el terreno.

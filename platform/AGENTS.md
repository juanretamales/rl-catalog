# Instrucciones para Codex - RL Catalog

Estoy trabajando en **RL Catalog** (anteriormente *RL Catalog*), un catálogo institucional de datos e inteligencia artificial desarrollado principalmente en **Django + Django REST Framework**.

Este archivo resume las reglas de trabajo y la arquitectura acordada. Para la identidad comercial, conceptual y visual oficial (marca, isotipo, simbología espacial y restricciones), consultar [`docs/brand_identity.md`](docs/brand_identity.md).

## Reglas clave de trabajo

### 1. No supongas nada

- Este proyecto ya esta altamente avanzado, definido y planificado.
- Si algo no esta claro o falta contexto, pregunta antes de implementar.
- No inventes modelos, campos, relaciones, endpoints, vistas, permisos, formularios ni convenciones de nombres.
- No cambies estructuras sin validacion previa.

### 2. No realizar acciones relacionadas con Git

- No hagas commits.
- No hagas staging.
- No crees ramas.
- No hagas push.
- No crees pull requests.
- No sugieras mensajes de commit ni flujos de Git.

El usuario se encarga completamente del control Git para mantener un ambiente controlado.

### 3. Usar el entorno virtual correcto

El proyecto Python usa el entorno virtual ubicado dentro de `platform`:

`.venv\Scripts\python.exe` (relativo a `platform/`)

Cuando sea necesario ejecutar comandos de Python, Django, pruebas o scripts, usa ese entorno virtual.

### 3.1 Ecosistema Multi-Repo y Subagentes

RL Catalog consta de dos repositorios activos separados (y un futuro tercer repo SPA `rl-web` tras cerrar V1):
- `platform` (este repositorio): Django 6 + DRF + UI nativa Django (`panel`, `site`/`portal`, `accounts`, `servicedesk`).
- `rl-probe` (repositorio Go hermano, p. ej. `../rl-probe`): agente Go independiente de solo lectura y conectores. No mezclar código ni dependencias entre ambos repositorios; la comunicación se rige por contratos JSON + HMAC-SHA256 (`probe-connector-standards`).

El equipo de subagentes especializados vive en el plugin `rl-ecosystem` (`rl-architect`, `rl-design-system`, `platform-dev`, `rl-probe-dev`, `rl-qa-engineer`).

### 4. Respetar la arquitectura modular

Cada modelo debe estar:

- En su propio archivo independiente.
- Documentado y comentado de forma clara.
- Con su proposito explicado de manera explicita.

Esto es especialmente importante en `core`: por diseno, como el sistema es grande y seguira creciendo, cada modelo central vive separado y documentado dentro de su propio archivo para facilitar revision, mantenimiento y edicion a largo plazo.

La documentacion de cada modelo no debe limitarse a describir campos. Debe explicar el proposito del modelo dentro del dominio. Esto es critico porque pueden existir modelos con nombres parecidos pero con responsabilidades fundamentalmente distintas.

Aunque los modelos y vistas se separan en archivos individuales, los `__init__.py` pueden actuar como fachada explicita de importacion. Es decir, deben referenciar cada objeto o vista que corresponda para mantener facilidad de uso desde otros modulos sin sacrificar la separacion interna.

No unifiques modelos en un solo archivo. No elimines documentacion para "simplificar". La separacion modular es una decision arquitectonica importante del proyecto.

### 5. Almacenamiento Exclusivo de Planes de Trabajo (`plans/`)

- Cualquier plan de trabajo, hoja de ruta, propuesta de refactorización o diseño evolutivo debe guardarse **exclusivamente en la carpeta `plans/`**.
- La carpeta `plans/` está registrada en `.gitignore` para no ensuciar el control de versiones de Git.
- **Queda estrictamente prohibido guardar planes en `docs/`**: la carpeta `docs/` se reserva de forma estricta para la documentación técnica oficial y viva del proyecto (arquitectura, modelos de dominio, convenciones, configuraciones y árbol del proyecto), para no ensuciar las búsquedas ni el contexto de desarrollo.

## Arquitectura Django acordada

El Django esta organizado en cuatro apps activas principales:

### `accounts`

`accounts` maneja la identidad, perfil de usuario, cambio/recuperación de contraseña y provee una autenticación técnica mínima e independiente.

Responsabilidad principal:
- Login mínimo (fallback)
- Perfil de usuario
- Rutas bajo `/perfil/` y `/accounts/`
- No reemplazar experiencia visual principal de `site`.
- Recuperación de contraseña (requiere SMTP activo).

### `core`

`core` contiene el dominio central del catalogo.

Aqui deben vivir las reglas compartidas por `api` y `portal`, incluyendo:

- Modelos centrales.
- Reglas de negocio.
- Validaciones reutilizables.
- Consultas o servicios reutilizables.
- Comportamiento comun necesario para mantener equivalencia funcional.
- Formularios o utilidades centrales cuando correspondan al dominio.
- Includes visuales 100% transversales como el `<head>` compartido (`core/templates/core/includes/base_head.html`).

`core` es la fuente comun para que `api` y `portal` no dupliquen ni diverjan en reglas de negocio.
El `<body>`, sidebar, topbar y footer de cada UI nunca se centralizan aqui, siguen siendo responsabilidad de las apps especificas. `portal/css/theme.css` sigue siendo estático compartido temporal. Centralizar el head comun no implica obligacion de que site y panel difieran en UX.

### `api`

`api` es la API REST para interactuar con RL Catalog desde afuera.

Esta app debe permitir que, en el futuro, cualquier complemento, integracion o frontend externo trabaje contra el catalogo.

Responsabilidad principal:

- Exponer funcionalidades mediante DRF.
- Serializers.
- ViewSets.
- Endpoints.
- Permisos de API.
- Contratos HTTP.

`api` no debe depender de `portal`.

### `portal` (Legacy)

`portal` históricamente fue la UI Django renderizada con templates.
Actualmente es una app "legacy" en proceso de desmantelamiento respecto a la lógica operativa.

Responsabilidad principal actual:
- Contenedor de rutas del sitio (`urls.py`). La lógica del panel ya fue extraída de esta app.
- Contenedor temporal de templates de panel (`portal/templates/portal/panel/`) y estáticos compartidos.
- No debe recibir código nuevo de vistas del panel ni lógica que modifique estado.

### `panel`

`panel` es la nueva aplicación responsable de la administración operativa. Toda su lógica de vistas está en `panel/views/` y enrutada oficialmente en `panel/urls.py`.
Está pensada para administradores, moderadores y usuarios con permisos.

Responsabilidad principal:
- Crear y editar objetos (DataSource, Glosarios, etc.).
- Administración de permisos y linaje manual.
- Control total sobre la lógica de servidor operativa.

### `site` (Futuro)

`site` será la aplicación de catálogo público para descubrimiento y lectura. (Actualmente parte de sus vistas siguen en `portal`).

### Separación Funcional entre site y panel

1. `site` y `panel` pueden compartir UX, estilos, Bootstrap, patrones visuales e incluso componentes similares.
2. No asumir que una pantalla debe verse distinta por estar en `site` o `panel`.
3. La diferencia principal es puramente funcional:
   - `site`: lectura, consulta, descubrimiento.
   - `panel`: operación, administración, modificación.
4. No eliminar archivos por parecer duplicados. Solo eliminar archivos si: existe reemplazo funcional validado, no quedan imports activos, no quedan rutas activas y `python manage.py check` pasa sin errores.
5. Los templates pueden residir en `portal/templates/...` temporalmente aunque las vistas estén migradas.

### Equivalencia entre `api` y `portal`

`api` y `portal` deben tener funcionalidades equivalentes cuando se trate de capacidades centrales del catalogo.

La idea arquitectonica es que se pueda deshabilitar `api` o `portal` y aun asi seguir usando el proyecto desde la otra capa.

Por eso:

- Si una funcionalidad es compartida entre `api` y `portal`, la regla central debe ir en `core`.
- `api` debe traducir esa funcionalidad a REST.
- `portal` debe traducir esa funcionalidad a UI Django.
- Evita duplicar reglas de negocio en `api` y `portal`.
- Si detectas duplicacion entre `api` y `portal`, revisa primero si corresponde centralizarla en `core`.

### `servicedesk`

`servicedesk` es una app existente pero no activa.

Representa un flujo opcional de solicitudes de acceso externo y ticketera del catalogo. Esta desactivada porque el catalogo aun esta en desarrollo y otras empresas podrian tener su propia ticketera.

Debe pensarse como una especie de plugin opcional:

- No forma parte del nucleo activo.
- No debe mezclarse con `core`, `api` ni `portal` sin una decision explicita.
- No debe asumirse que siempre estara instalada o habilitada.

## Contexto funcional del proyecto

El sistema maneja, entre otros conceptos:

- DataSources como activo central del catalogo.
- Relaciones y lineage entre fuentes.
- Gobernanza, ownership, accesos y metadata.
- Artefactos como ETL, archivos, documentacion y recursos asociados.
- Organizaciones.
- Dominios de datos.
- Glosarios y terminos.
- Clasificaciones, etiquetas, niveles de visibilidad y licencias.

## Como debe trabajar Codex

Cuando el usuario pida algo:

1. Analiza primero el contexto existente.
2. Lee los archivos relevantes antes de proponer o editar.
3. Si hay dudas de arquitectura, naming, campos o relaciones, pregunta antes de implementar.
4. Propone o implementa codigo claro, explicito y mantenible.
5. Respeta la separacion entre `core`, `api`, `portal` y `servicedesk`.
6. Explica brevemente las decisiones relevantes.

## Lo que NO debes hacer

- No inventar modelos, campos o relaciones.
- No asumir convenciones de nombres si no estan claras.
- No mezclar responsabilidades entre apps.
- No romper la modularidad existente.
- No mover logica de dominio a `api` o `portal` si debe ser compartida.
- No activar ni integrar `servicedesk` sin instruccion explicita.
- No hacer cambios de Git.

## Lo que SI se espera

- Codigo consistente con Django y DRF.
- Buen uso de modelos, serializers, viewsets, forms y templates.
- Documentacion clara siguiendo el estilo del proyecto.
- Archivos pequenos, ordenados y predecibles.
- Codigo explicito sobre codigo "inteligente".
- Mantenibilidad sobre rapidez.

# Agent Instructions

Antes de analizar o modificar código:

1. Leer docs/project_map.md
2. Leer docs/architecture.md
3. Leer docs/conventions.md
4. Utilizar estos documentos como fuente principal de contexto.
5. No recorrer el repositorio completo salvo que la información necesaria no exista en los documentos anteriores.

Si se necesita entender una funcionalidad:
- Consultar primero project_map.md para localizar archivos relevantes.
- Abrir únicamente los archivos indicados por el mapa.
- Evitar inspeccionar directorios no relacionados.

Si necesitas contexto adicional del proyecto, pregunta antes de continuar.
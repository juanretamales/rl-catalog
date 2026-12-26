# RL Catalog — Identidad Corporativa y Visual

> **Fuente única de verdad** para la identidad comercial, conceptual y visual de **RL Catalog** (anteriormente *RL Catalog*).  
> Este documento rige toda referencia de marca en documentación, interfaces web (`Site`, `Panel`, `Accounts`) y materiales públicos.

---

## 1. Identidad Oficial

* **Nombre comercial oficial:** **RL Catalog**
* **Marca principal / paraguas:** **RL**
* **Nombre anterior:** RL Catalog *(conservado únicamente en referencias históricas y elementos técnicos protegidos)*
* **Nombre futuro del repositorio:** `rl-catalog`
* **Origen del nombre:** **Retamales Lepe** (apellidos del creador original). **RL** no es un acrónimo funcional ni alude a productos o franquicias de terceros; no deben inventarse significados alternativos para sus iniciales.
* **Identidad conceptual:** Exploración, descubrimiento y navegación espacial.

---

## 2. Filosofía del Producto

RL Catalog conserva la filosofía fundacional del proyecto:

* Descubrimiento progresivo de activos de datos, información y recursos tecnológicos.
* Catalogación incremental y flexibilidad por diseño.
* Comprensión de las relaciones y linaje entre activos.
* Arquitectura modular, extensible e independiente de tecnologías específicas.
* Gobernanza adaptable a las necesidades de cada organización.

La identidad transmite que cada organización posee un universo de información que puede explorar, descubrir, comprender y gobernar de forma progresiva.

---

## 3. Isotipo Oficial (Estrella de Navegación de 6 Puntas — Variante C)

El isotipo oficial sustituye el antiguo símbolo de timón por una **estrella de navegación espacial de seis puntas** con **núcleo geométrico central**.

### 3.1. Geometría del Símbolo

* **Seis puntas** con distribución radial simétrica y separación angular uniforme de **60°**.
* **Eje vertical pronunciado** (`R_v > R_d`) que aporta direccionalidad de instrumento de navegación.
* **Núcleo geométrico central** definido mediante un marco hexagonal en espacio negativo que envuelve un núcleo sólido, simbolizando el sistema central y el conocimiento de los activos.
* **Sin círculos sólidos exteriores**, sin triángulos superpuestos (sin hexagrama), sin degradados ni efectos 3D indispensables.
* **Silueta monocromática:** utiliza `fill="currentColor"` en templates inline (heredando `--color-primary` / `text-primary`) y soporte `prefers-color-scheme` en el SVG independiente de favicon.

### 3.2. Significado Simbólico

Las seis puntas representan simbólicamente:
1. Exploración
2. Descubrimiento
3. Catalogación
4. Relaciones y linaje
5. Gobernanza
6. Observabilidad

El núcleo central representa el sistema y el conocimiento consolidado de los activos de la organización. Estos conceptos son simbólicos y no definen módulos ni servicios independientes.

### 3.3. Variantes Autorizadas

| Variante | Archivo / Include | Uso autorizado |
| :--- | :--- | :--- |
| **Estática (sin órbita)** | `portal/static/imgs/icon.svg`, `portal/static/imgs/icon.png`, `core/includes/brand_mark.html` | Favicon (`16 px`), topbar/navbar (`32–36 px`), badges, documentos y representación monocromática. |
| **Órbita animada** | `portal/static/imgs/icon-orbit.svg`, `core/includes/brand_orbit.html` | Pantallas de autenticación (`login`), estados de carga (*loading*) y hero/animación principal. Mantiene puntos finos orbitales fijos y hace girar los **3 nodos orbitales gruesos** alrededor del núcleo central (respeta `prefers-reduced-motion: reduce`). |

---

## 4. Lenguaje Espacial vs. Nomenclatura Técnica

| Concepto espacial | Representación conceptual |
| :--- | :--- |
| Universo | Ecosistema de información |
| Estrella | Activo individual |
| Constelación | Conjunto de activos relacionados |
| Galaxia | Dominio de datos |
| Sonda | Agente de descubrimiento remoto |
| Cartografía estelar | Representación de activos y relaciones |
| Observatorio | Observación y monitoreo |
| Centro de mando | Plataforma central |
| Estrella de navegación | Identidad de RL Catalog |

**Regla estricta de separación:** estas metáforas pertenecen exclusivamente a la identidad conceptual y visual. **No reemplazan la terminología técnica ni el lenguaje ubicuo del dominio** (`DataSource`, `Artifact`, `DataDomain`, `TechnicalAsset`, etc.).

---

## 5. Principios Visuales y Ecosistema RL

* **Tono visual:** precisión, orientación, conocimiento, conectividad, profesionalismo y neutralidad tecnológica. Evitar estética excesivamente decorativa o de ciencia ficción literal (sin planetas, naves espaciales, fondos estrellados o brillos excesivos).
* **Sistema de diseño:** conservar la paleta y tokens en [`portal/static/portal/css/base/variables.css`](../portal/static/portal/css/base/variables.css) con paridad Light/Dark.
* **Nomenclatura conceptual del ecosistema RL:** `RL Catalog` (plataforma central), `RL Probe` (descubrimiento remoto), `RL Atlas` (cartografía y linaje), `RL Sentinel` (seguridad y auditoría), `RL Observatory` (observabilidad), `RL Hub` (extensiones). Esta nomenclatura es conceptual y no implica crear módulos ni repositorios adicionales.

---

## 6. Referencias Técnicas Protegidas (Transición Controlada)

Para preservar estabilidad operativa y compatibilidad durante la transición desde *RL Catalog*, permanecen intactos hasta un plan técnico independiente:
* Aplicaciones Django, paquetes Python, modelos (`RLProbeNode`), migraciones, handlers (`core/datasource_handlers/types/rl.py`), comandos (`seed_rl.py`), variables de entorno (`RL_PROBE_SECRETS`, `RL_PLUGINS`), configuración de base de datos (`rl`), contenedores Docker y el repositorio hermano `rl-probe`.

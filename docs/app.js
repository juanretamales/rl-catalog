(() => {
  const root = document.documentElement;
  const themeBtn = document.getElementById("themeToggle");
  const themeLabel = document.getElementById("themeLabel");
  const menuBtn = document.getElementById("menuToggle");
  const navLinks = document.getElementById("navLinks");
  const heroImg = document.getElementById("heroPreviewImg");

  const galleryTabs = document.querySelectorAll("[data-gallery-tab]");
  const galleryImg = document.getElementById("galleryImg");
  const galleryBadge = document.getElementById("galleryBadge");
  const galleryTitle = document.getElementById("galleryTitle");
  const galleryDesc = document.getElementById("galleryDesc");
  const galleryBullets = document.getElementById("galleryBullets");
  const galleryUrl = document.getElementById("galleryUrl");

  const galleryData = {
    home: {
      light: "assets/site-home-light.png",
      dark: "assets/site-home-dark.png",
      alt: "Portal de descubrimiento de RL Catalog",
      badge: "Site · Descubrimiento",
      title: "Portal de descubrimiento institucional",
      desc: "Buscador global unificado, dominios temáticos, KPIs del catálogo y acceso directo a activos recientes sin exponer acciones destructivas.",
      bullets: [
        "Búsqueda global con respeto estricto de visibilidad (PUB, INT, IOR, RSI, RES).",
        "Cambio instantáneo Light/Dark y soporte white-label desde variables.css.",
        "Navegación responsiva móvil, tablet y desktop sin quiebres."
      ],
      url: "rl.local/",
    },
    explorer: {
      light: "assets/site-explorer-light.png",
      dark: "assets/site-explorer-dark.png",
      alt: "Explorador del catálogo con árbol de tipos",
      badge: "Site · Catálogo",
      title: "Explorador con árbol de tipos y filtros",
      desc: "Doble barra lateral para filtrar fuentes de datos e IA por motor, organización, dominio, estado y clasificación.",
      bullets: [
        "Árbol jerárquico de tipos (SQL, NoSQL, OpenAPI, IA y MCP).",
        "Filtros combinables persistidos en la URL para compartir búsquedas.",
        "Tarjetas con contexto organizacional, dominio y nivel de visibilidad."
      ],
      url: "rl.local/fuentes-de-datos/",
    },
    detail: {
      light: "assets/site-detail-light.png",
      dark: "assets/site-detail-dark.png",
      alt: "Ficha técnica de DataSource",
      badge: "Site · Ficha Técnica",
      title: "Estructura, diagramas ERD/API y gobernanza",
      desc: "Vista en pestañas con columnas, descripciones de negocio separadas del DDL técnico, responsables y permisos efectivos.",
      bullets: [
        "Separación estricta entre source_description (técnico) y description (negocio).",
        "Diagramas interactivos de tablas, llaves foráneas y endpoints OpenAPI.",
        "Solicitud de acceso integrada vía ServiceDesk opcional."
      ],
      url: "rl.local/fuentes-de-datos/DS_CORE/",
    },
    lineage: {
      light: "assets/site-lineage-light.png",
      dark: "assets/site-lineage-dark.png",
      alt: "Mapa de linaje global",
      badge: "Site · Linaje y Mapa Estelar",
      title: "Linaje end-to-end de datos hacia IA",
      desc: "Visualiza dependencias desde sondas Probe, tablas y volúmenes hasta pipelines RAG, modelos y herramientas MCP.",
      bullets: [
        "Linaje automático por Foreign Keys y relaciones manuales entre DataSources.",
        "Trazabilidad completa de Artifacts (ML_TRAINING, RAG_PIPELINE, AI_AGENT).",
        "Consulta optimizada en O(1) queries SQL."
      ],
      url: "rl.local/linaje/",
    },
    panel: {
      light: "assets/panel-admin-light.png",
      dark: "assets/panel-admin-dark.png",
      alt: "Panel administrativo de RL Catalog",
      badge: "Panel · Operación y CRUD",
      title: "Centro de gobierno, conflictos y calidad",
      desc: "Interfaz dedicada para stewards y administradores: CRUD completo, resolución 3-way de conflictos, Time Machine, observabilidad y calidad.",
      bullets: [
        "Centro de conflictos (/panel/conflicts/) para aprobar o fusionar cambios de esquema.",
        "Time Machine (/panel/structures/<id>/history/) con deltas de filas y tablas archivadas.",
        "Tableros de salud (/panel/observability/) y calidad (/panel/quality/)."
      ],
      url: "rl.local/panel/datasources/",
    },
  };

  let activeGalleryKey = "home";

  function applyTheme(theme) {
    const isDark = theme === "dark";
    root.setAttribute("data-theme", theme);
    localStorage.setItem("rl-pages-theme", theme);

    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", String(isDark));
      themeBtn.setAttribute("aria-label", isDark ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
    }
    if (themeLabel) {
      themeLabel.textContent = isDark ? "Claro" : "Oscuro";
    }
    if (heroImg) {
      heroImg.src = isDark ? "assets/site-home-dark.png" : "assets/site-home-light.png";
    }
    renderGallery(activeGalleryKey);
  }

  function renderGallery(key) {
    activeGalleryKey = key;
    const item = galleryData[key];
    if (!item || !galleryImg) return;

    const isDark = root.getAttribute("data-theme") === "dark";
    galleryImg.src = isDark ? item.dark : item.light;
    galleryImg.alt = item.alt;
    if (galleryBadge) galleryBadge.textContent = item.badge;
    if (galleryTitle) galleryTitle.textContent = item.title;
    if (galleryDesc) galleryDesc.textContent = item.desc;
    if (galleryUrl) galleryUrl.textContent = item.url;
    if (galleryBullets) {
      galleryBullets.innerHTML = "";
      item.bullets.forEach((text) => {
        const li = document.createElement("li");
        li.textContent = text;
        galleryBullets.appendChild(li);
      });
    }

    galleryTabs.forEach((btn) => {
      const selected = btn.getAttribute("data-gallery-tab") === key;
      btn.setAttribute("aria-selected", String(selected));
    });
  }

  const saved = localStorage.getItem("rl-pages-theme");
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (prefersDark ? "dark" : "light"));

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
    });
  }

  if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(isOpen));
    });
  }

  galleryTabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      renderGallery(btn.getAttribute("data-gallery-tab"));
    });
  });

  // Quickstart tabs
  const quickTabs = document.querySelectorAll("[data-quick-tab]");
  const quickCode = document.getElementById("quickstartCode");
  const quickFilename = document.getElementById("quickstartFilename");
  const copyBtn = document.getElementById("copyQuickstartBtn");

  const quickSnippets = {
    platform: {
      title: "platform (Django 6 + DRF)",
      code: `cd platform
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe manage.py migrate
.\\.venv\\Scripts\\python.exe manage.py seed_ai_governance
.\\.venv\\Scripts\\python.exe manage.py runserver`,
    },
    probe: {
      title: "rl-probe (Agente Go Read-Only)",
      code: `# 1. Genera un token efímero en /panel/probenodes/
rl-probe enroll --rl-url http://127.0.0.1:8000 --token rlp_enroll_xxxxxxxx --config config.yaml

# 2. Inicia el agente Read-Only
rl-probe serve --config config.yaml

# 3. Exporta auditoría a S3, SIEM o Syslog
rl-probe audit export --config config.yaml`,
    },
    security: {
      title: "Security Gate local (OWASP ZAP + Tests)",
      code: `# Suite de pruebas automatizadas en platform
cd platform && .\\.venv\\Scripts\\python.exe scripts\\run_all_tests.py

# Escaneo dinámico OWASP ZAP (Web + OpenAPI) en Docker efímero
docker compose -f docker-compose.strix.yml --env-file .env.strix up -d --wait
docker compose -f docker-compose.strix.yml --env-file .env.strix --profile zap run --rm zap
docker compose -f docker-compose.strix.yml down -v --remove-orphans`,
    },
  };

  function renderQuickstart(key) {
    const item = quickSnippets[key];
    if (!item || !quickCode) return;
    quickCode.textContent = item.code;
    if (quickFilename) quickFilename.textContent = item.title;
    quickTabs.forEach((btn) => {
      btn.setAttribute("aria-selected", String(btn.getAttribute("data-quick-tab") === key));
    });
  }

  quickTabs.forEach((btn) => {
    btn.addEventListener("click", () => renderQuickstart(btn.getAttribute("data-quick-tab")));
  });

  if (copyBtn && quickCode) {
    copyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(quickCode.textContent);
        const orig = copyBtn.textContent;
        copyBtn.textContent = "Copiado";
        setTimeout(() => {
          copyBtn.textContent = orig;
        }, 1500);
      } catch {
        copyBtn.textContent = "Copia manual";
      }
    });
  }

  // Interactive Animated Architecture Diagram
  const archButtons = document.querySelectorAll("[data-arch-flow]");
  const archGroups = document.querySelectorAll(".arch-group");
  const archCaption = document.getElementById("archCaptionBar");

  const archCaptions = {
    all: "<strong>Flujo completo:</strong> Los usuarios consultan el catálogo en <strong>Site</strong> o vía <strong>API REST</strong>; los stewards operan desde <strong>Panel</strong>; y <strong>rl-probe</strong> recolecta metadatos <em>Read-Only / Zero-Data</em> desde tu VPC bajo firma <strong>Ed25519 / HMAC-SHA256</strong>.",
    discovery: "<strong>1. Descubrimiento:</strong> Lectores y clientes externos consultan <strong>Site</strong> o <strong>API REST</strong>; <code>core</code> filtra cada resultado según su nivel de visibilidad (<code>PUB</code>, <code>INT</code>, <code>IOR</code>, <code>RSI</code>, <code>RES</code>) sin exponer acciones administrativas.",
    probe: "<strong>2. Introspección Zero-Trust:</strong> <code>ProbeClient</code> firma peticiones con <code>Ed25519 / HMAC-SHA256</code> y <code>Nonce</code> anti-replay hacia <strong>rl-probe (Go)</strong>, que inspecciona 10 conectores DB y 4 fuentes no-BD en modo <em>100% Read-Only</em> dentro de su <code>effectiveScope</code> local y exporta auditoría a S3/SIEM/Syslog.",
    governance: "<strong>3. Gobernanza y Seguridad:</strong> Stewards, administradores y comités DAMA gestionan activos, conflictos 3-way, Time Machine y solicitudes temporales de <strong>ServiceDesk</strong> desde <strong>Panel</strong>."
  };

  archButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const flow = btn.getAttribute("data-arch-flow");
      archButtons.forEach((b) => b.classList.toggle("is-active", b === btn));
      archGroups.forEach((g) => {
        const flows = (g.getAttribute("data-flows") || "").split(/\s+/);
        const active = flow === "all" || flows.includes(flow);
        g.classList.toggle("is-dimmed", !active);
        g.classList.toggle("is-highlighted", flow !== "all" && active);
      });
      if (archCaption && archCaptions[flow]) {
        archCaption.innerHTML = archCaptions[flow];
      }
    });
  });

  // Searchable Connector Catalog (OpenMetadata-style browser)
  const connSearch = document.getElementById("connectorSearch");
  const connFilterBtns = document.querySelectorAll("[data-conn-filter]");
  const connGrid = document.getElementById("connectorGrid");
  const connCount = document.getElementById("connectorCount");
  const connEmpty = document.getElementById("connectorEmptyState");
  let activeConnFilter = "all";

  const fallbackSvg = `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="display:none"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>`;

  function renderConnectorGrid() {
    if (!connGrid || !window.RL_CONNECTORS) return;
    const sorted = [...window.RL_CONNECTORS].sort((a, b) =>
      a.name.localeCompare(b.name, "es", { sensitivity: "base" })
    );
    connGrid.innerHTML = sorted.map((c) => {
      const isBeta = c.status === "BETA";
      const isDbLike = ["db", "warehouse", "nosql", "storage"].includes(c.category);
      const iconHtml = c.iconSvg
        ? c.iconSvg
        : `<img class="connector-brand-img" src="${c.iconUrl || `https://cdn.simpleicons.org/${c.iconSlug}`}" alt="${c.name}" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='inline-flex';" />${fallbackSvg}`;
      return `
        <a href="connector.html?id=${c.id}" class="connector-tile connector-card ${isBeta ? "connector-tile--beta" : ""}" data-conn-category="${c.category}" data-conn-status="${c.status}" data-conn-keywords="${c.keywords || ""}">
          ${isBeta ? '<span class="connector-beta-badge">BETA</span>' : ""}
          <span class="connector-icon ${isDbLike ? "connector-icon--db" : "connector-icon--other"}" aria-hidden="true">
            ${iconHtml}
          </span>
          <span class="connector-tile-name">${c.name}</span>
          <span class="connector-tile-sub">${c.categoryLabel}</span>
        </a>`;
    }).join("");
  }

  function filterConnectors() {
    const connCards = document.querySelectorAll(".connector-card");
    if (!connCards.length) return;
    const query = (connSearch ? connSearch.value : "").trim().toLowerCase();
    let visible = 0;
    let validated = 0;
    let beta = 0;

    connCards.forEach((card) => {
      const cat = card.getAttribute("data-conn-category") || "";
      const status = card.getAttribute("data-conn-status") || "";
      const keywords = (card.getAttribute("data-conn-keywords") || "").toLowerCase();
      const text = card.textContent.toLowerCase();
      const matchesCat = activeConnFilter === "all" || cat === activeConnFilter;
      const matchesQuery = !query || text.includes(query) || keywords.includes(query);
      const show = matchesCat && matchesQuery;
      card.hidden = !show;
      if (show) {
        visible += 1;
        if (status === "BETA") beta += 1;
        else validated += 1;
      }
    });

    if (connCount) {
      connCount.textContent = visible === 1
        ? `Mostrando 1 conector (${validated} validado, ${beta} beta)`
        : `Mostrando ${visible} conectores (${validated} validados, ${beta} beta)`;
    }
    if (connEmpty) {
      connEmpty.hidden = visible > 0;
    }
  }

  renderConnectorGrid();
  filterConnectors();

  if (connSearch) {
    connSearch.addEventListener("input", filterConnectors);
  }

  connFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeConnFilter = btn.getAttribute("data-conn-filter") || "all";
      connFilterBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      filterConnectors();
    });
  });
})();

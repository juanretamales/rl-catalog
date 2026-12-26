# 🚀 Guía de Comandos Útiles (Copiar y Pegar) - RL Catalog

Este documento recopila todos los comandos completos y listos para ejecutar directamente desde la terminal de **PowerShell** en la carpeta `platform/`.

---

## 1. 🧪 Pruebas Aisladas de API REST
Ejecutan la suite de endpoints de DRF con base de datos SQLite en memoria (aislada de PostgreSQL físico):

```powershell
# Ejecutar toda la suite de tests de API con reporte detallado
.\.venv\Scripts\python.exe scripts/run_api_tests.py

# Ejecutar un test de endpoint específico con pytest
.\.venv\Scripts\python.exe -m pytest api/tests/test_api_datasource.py -v
.\.venv\Scripts\python.exe -m pytest api/tests/test_api_structure.py -v
.\.venv\Scripts\python.exe -m pytest api/tests/test_api_organization.py -v
.\.venv\Scripts\python.exe -m pytest api/tests/test_api_glossary.py -v
.\.venv\Scripts\python.exe -m pytest api/tests/test_api_tag.py -v
```

---

## 2. 🌐 Pruebas Funcionales de Portal / Site
Ejecutan las validaciones de templates, vistas, contextos, filtros y reglas de visibilidad:

```powershell
# Ejecutar toda la suite funcional de Portal/Site con SQLite en memoria
.\.venv\Scripts\python.exe scripts/run_portal_tests.py

# Ejecutar un test de pantalla específico con pytest
.\.venv\Scripts\python.exe -m pytest portal/tests/test_site_home.py -v
.\.venv\Scripts\python.exe -m pytest portal/tests/test_site_catalog_list.py -v
.\.venv\Scripts\python.exe -m pytest portal/tests/test_site_datasource.py -v
.\.venv\Scripts\python.exe -m pytest portal/tests/test_site_glossary.py -v
.\.venv\Scripts\python.exe -m pytest portal/tests/test_site_visibility.py -v
```

---

## 3. 📸 Suite Visual Exhaustiva (Playwright + Chrome)
Captura las 96 pantallas del catálogo público, panel administrativo, cuentas y API docs:

```powershell
# 1. Capturar todas las 96 pantallas en Desktop (1440x900) y Mobile (390x844)
#    (Genera 192 imágenes PNG y actualiza docs/visual_snapshots/index.html)
.\.venv\Scripts\python.exe scripts/capture_visual_snapshots.py

# 2. Auditar regresión visual comparando contra la línea base oficial
.\.venv\Scripts\python.exe scripts/compare_visual_snapshots.py

# 3. Actualizar la línea base visual (aprobar cambios o nuevas pantallas)
.\.venv\Scripts\python.exe scripts/compare_visual_snapshots.py --update-baseline

# 4. Abrir la Galería Visual Web interactiva en tu navegador
Start-Process "docs/visual_snapshots/index.html"
```

---

## 4. ⚙️ Chequeos de Integridad Django
Comandos de diagnóstico rápido de configuración, modelos y base de datos:

```powershell
# Verificar integridad de modelos, URLs y dependencias (debe reportar 0 issues)
.\.venv\Scripts\python.exe manage.py check

# Verificar si hay migraciones pendientes o inconsistencias de esquemas
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run

# Aplicar migraciones a la base de datos
.\.venv\Scripts\python.exe manage.py migrate

# Iniciar servidor local de desarrollo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

---

## 5. 🧬 Scripts de Dominio y Simulación
```powershell
# Simular deriva de esquemas (drift) y reconciliación no destructiva
.\.venv\Scripts\python.exe scripts/test_schema_drift_simulation.py
```

---

## 6. ⚡ Atajos Rápidos con el Script `rl_dev.ps1`
Hemos dejado un script en PowerShell que resume todo esto en atajos cortos o un menú interactivo:

```powershell
# Menú interactivo con opciones numeradas
.\scripts\rl_dev.ps1

# O ejecutar directamente por parámetro:
.\scripts\rl_dev.ps1 api        # Tests de API REST
.\scripts\rl_dev.ps1 portal     # Tests de Portal/Site
.\scripts\rl_dev.ps1 visual     # Captura visual de 96 pantallas
.\scripts\rl_dev.ps1 diff       # Comparar regresión visual
.\scripts\rl_dev.ps1 baseline   # Actualizar línea base oficial
.\scripts\rl_dev.ps1 gallery    # Abrir galería web en Chrome
.\scripts\rl_dev.ps1 check      # Chequeo de integridad Django
.\scripts\rl_dev.ps1 server     # Iniciar servidor Django en 127.0.0.1:8000
```

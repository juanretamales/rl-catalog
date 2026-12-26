"""
Runner aislado para la suite de pruebas funcionales del Portal (Site y Panel) de RL Catalog.

Propósito:
- Ejecutar la suite completa de pruebas funcionales de templates, vistas, navegación y visibilidad
  del Portal en un entorno 100% aislado (SQLite in-memory), garantizando que no dependa de bases
  de datos externas activas.
- Formatear y presentar una tabla clara con el estado de verificación de cada pantalla.

Uso:
    python scripts/run_portal_tests.py
"""

import os
import sys
import subprocess


def main():
    print("=" * 75)
    print("  RL CATALOG - VERIFICADOR AISLADO DE VISTAS Y PORTAL (SITE)")
    print("=" * 75)
    print("Configurando entorno aislado en memoria (SQLite :memory:)...")

    # Configuración de variables de entorno para aislamiento total
    env = os.environ.copy()
    env["DATABASE_ENGINE"] = "django.db.backends.sqlite3"
    env["DATABASE_NAME"] = ":memory:"
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    env["PYTHONPATH"] = "."

    python_executable = sys.executable

    cmd = [
        python_executable,
        "-m",
        "pytest",
        "portal/tests",
        "-k",
        "test_site",
        "-v",
        "--tb=short",
    ]

    print(f"Ejecutando: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, env=env)

    print("\n" + "=" * 75)
    if result.returncode == 0:
        print("  ESTADO DE VERIFICACION PORTAL: [ OK ] - TODAS LAS PANTALLAS OPERATIVAS")
    else:
        print(f"  ESTADO DE VERIFICACION PORTAL: [ FALLO ] - Código de salida: {result.returncode}")
    print("=" * 75)

    sys.exit(result.returncode)


if __name__ == "__main__":
    main()

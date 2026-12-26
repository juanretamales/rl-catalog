"""
Runner aislado para la suite de pruebas de API de RL Catalog.

Propósito:
- Ejecutar la suite completa de pruebas de endpoints de la API (/api/*) en un entorno 100%
  aislado (SQLite in-memory), garantizando que no dependa de bases de datos externas activas.
- Formatear y presentar una tabla clara con el estado de verificación de cada endpoint.

Uso:
    python scripts/run_api_tests.py
"""

import os
import sys
import subprocess


def main():
    print("=" * 75)
    print("  RL CATALOG - VERIFICADOR AISLADO DE ENDPOINTS API (REST)")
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
        "api/tests",
        "-k",
        "test_api",
        "-v",
        "--tb=short",
    ]

    print(f"Ejecutando: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, env=env)

    print("\n" + "=" * 75)
    if result.returncode == 0:
        print("  ESTADO DE VERIFICACION API: [ OK ] - TODOS LOS ENDPOINTS OPERATIVOS")
    else:
        print(f"  ESTADO DE VERIFICACION API: [ FALLO ] - Código de salida: {result.returncode}")
    print("=" * 75)

    sys.exit(result.returncode)


if __name__ == "__main__":
    main()

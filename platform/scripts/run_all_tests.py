r"""Runner maestro aislado para TODAS las suites de pruebas de RL Catalog.

Ejecuta sin filtros ocultos las pruebas de `core`, `api`, `portal`, `panel`,
`accounts` y `servicedesk` usando SQLite en memoria (`:memory:`), sin requerir
PostgreSQL ni Oracle activos.

Uso:
    .\.venv\Scripts\python.exe scripts/run_all_tests.py
    .\.venv\Scripts\python.exe scripts/run_all_tests.py --suite panel
    .\.venv\Scripts\python.exe scripts/run_all_tests.py -- -k probenode
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

PLATFORM_ROOT = Path(__file__).resolve().parents[1]

SUITES: dict[str, list[str]] = {
    "core": ["core/tests"],
    "api": ["api/tests"],
    "portal": ["portal/tests"],
    "panel": ["panel/tests"],
    "accounts": ["accounts/tests"],
    "servicedesk": ["servicedesk/tests.py"],
}


def existing_targets(selected: list[str]) -> list[str]:
    targets: list[str] = []
    for key in selected:
        for rel in SUITES[key]:
            full = PLATFORM_ROOT / rel
            if full.is_file():
                targets.append(rel)
            elif full.is_dir() and any(full.rglob("test_*.py")):
                targets.append(rel)
    return targets


def main() -> int:
    parser = argparse.ArgumentParser(description="Runner unificado de pruebas de RL Catalog")
    parser.add_argument(
        "--suite",
        choices=["all", *SUITES.keys()],
        default="all",
        help="Suite específica a ejecutar (por defecto: all)",
    )
    parser.add_argument(
        "pytest_args",
        nargs=argparse.REMAINDER,
        help="Argumentos adicionales para pytest (prefijados con --)",
    )
    args = parser.parse_args()

    selected = list(SUITES.keys()) if args.suite == "all" else [args.suite]
    targets = existing_targets(selected)
    if not targets:
        print(f"[ERROR] No se encontraron archivos de prueba para la selección: {selected}")
        return 1

    extra = [a for a in args.pytest_args if a != "--"]

    env = os.environ.copy()
    env["DATABASE_ENGINE"] = "django.db.backends.sqlite3"
    env["DATABASE_NAME"] = ":memory:"
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    env["PYTHONPATH"] = str(PLATFORM_ROOT)

    print("=" * 78)
    print("  RL CATALOG - RUNNER MAESTRO AISLADO (SQLite :memory:)")
    print("=" * 78)
    print(f"Suites detectadas: {', '.join(targets)}")

    cmd = [sys.executable, "-m", "pytest", *targets, "-v", "--tb=short", *extra]
    print(f"Ejecutando: {' '.join(cmd)}\n")

    result = subprocess.run(cmd, cwd=str(PLATFORM_ROOT), env=env)

    print("\n" + "=" * 78)
    if result.returncode == 0:
        print("  ESTADO GLOBAL DE VERIFICACION: [ OK ] - TODAS LAS SUITES EN VERDE")
    else:
        print(f"  ESTADO GLOBAL DE VERIFICACION: [ FALLO ] - Código de salida: {result.returncode}")
    print("=" * 78)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())

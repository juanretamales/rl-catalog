"""
Comparador de Regresión Visual para RL Catalog.

Propósito:
- Comparar las capturas de pantalla actuales (`docs/visual_snapshots/*.png`)
  contra una línea base aprobada (`docs/visual_snapshots/baseline/*.png`).
- Calcular el porcentaje de discrepancia visual y generar imágenes de diferencia
  resaltando cambios no intencionales.
- Permitir la actualización de la línea base con el flag `--update-baseline`
  cuando los cambios de diseño sean intencionales y aprobados.

Uso:
    python scripts/compare_visual_snapshots.py                 # Ejecuta la comparación
    python scripts/compare_visual_snapshots.py --update-baseline # Establece las capturas actuales como baseline
"""

import os
import sys
import glob
import shutil
from PIL import Image, ImageChops, ImageDraw

SNAPSHOTS_DIR = os.path.abspath(os.path.join("docs", "visual_snapshots"))
BASELINE_DIR = os.path.join(SNAPSHOTS_DIR, "baseline")
DIFF_DIR = os.path.join(SNAPSHOTS_DIR, "diffs")
TOLERANCE_PERCENT = 2.0  # Tolerancia máxima permitida (2% de píxeles diferentes)


def update_baseline():
    """Copia las capturas actuales como la nueva línea base oficial para todas las categorías."""
    png_files = glob.glob(os.path.join(SNAPSHOTS_DIR, "**", "*.png"), recursive=True)
    # Filtrar baseline y diffs
    png_files = [f for f in png_files if "baseline" not in f and "diffs" not in f]

    if not png_files:
        print("[ERROR] No se encontraron capturas. Ejecuta primero capture_visual_snapshots.py.")
        sys.exit(1)

    for src in png_files:
        rel_sub = os.path.relpath(src, SNAPSHOTS_DIR)
        dst = os.path.join(BASELINE_DIR, rel_sub)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

    print("=" * 80)
    print("  LINEA BASE VISUAL ACTUALIZADA EXITOSAMENTE [ OK ]")
    print(f"  {len(png_files)} capturas guardadas en: {BASELINE_DIR}")
    print("=" * 80)


def calculate_image_diff(img1, img2):
    """Calcula la diferencia píxel a píxel y genera una imagen diff resaltada."""
    # Asegurar mismo tamaño
    if img1.size != img2.size:
        return 100.0, None

    # Diferencia absoluta
    diff = ImageChops.difference(img1.convert("RGB"), img2.convert("RGB"))
    if not diff.getbbox():
        return 0.0, None
    stat = diff.getextrema()
    
    # Calcular cantidad de píxeles no idénticos
    diff_pixels = 0
    total_pixels = img1.size[0] * img1.size[1]
    
    # Crear imagen de resaltado (fondo semitransparente con cambios en magenta)
    highlight = img2.convert("RGBA")
    diff_data = list(getattr(diff, "get_flattened_data", diff.getdata)())
    highlight_data = []

    for pixel in diff_data:
        # Si la suma RGB de diferencia supera un umbral de ruido (10)
        if sum(pixel) > 10:
            diff_pixels += 1
            highlight_data.append((255, 0, 128, 255))  # Magenta brillante para cambios
        else:
            highlight_data.append((0, 0, 0, 0))

    highlight_mask = Image.new("RGBA", img1.size)
    highlight_mask.putdata(highlight_data)

    composite = Image.alpha_composite(highlight, highlight_mask)
    mismatch_ratio = (diff_pixels / total_pixels) * 100.0

    return mismatch_ratio, composite


def main():
    if "--update-baseline" in sys.argv:
        update_baseline()
        sys.exit(0)

    print("=" * 75)
    print("  RL CATALOG - AUDITOR DE REGRESION VISUAL")
    print("=" * 75)

    if not os.path.exists(BASELINE_DIR):
        print("[AVISO] No existe una línea base previa (docs/visual_snapshots/baseline/).")
        print("        Estableciendo las capturas actuales como línea base inicial...")
        update_baseline()
        sys.exit(0)

    os.makedirs(DIFF_DIR, exist_ok=True)
    current_files = glob.glob(os.path.join(SNAPSHOTS_DIR, "**", "*.png"), recursive=True)
    current_files = [f for f in current_files if "baseline" not in f and "diffs" not in f]

    if not current_files:
        print("[ERROR] No hay capturas en docs/visual_snapshots/. Ejecuta scripts/capture_visual_snapshots.py.")
        sys.exit(1)

    has_failures = False
    print(f"Comparando {len(current_files)} capturas contra línea base (Tolerancia: {TOLERANCE_PERCENT}%)...\n")

    for current_path in current_files:
        rel_sub = os.path.relpath(current_path, SNAPSHOTS_DIR)
        baseline_path = os.path.join(BASELINE_DIR, rel_sub)

        if not os.path.exists(baseline_path):
            print(f"  [NUEVA PANTALLA] {rel_sub} (sin línea base previa)")
            continue

        with Image.open(current_path) as img_curr, Image.open(baseline_path) as img_base:
            mismatch_percent, diff_image = calculate_image_diff(img_base, img_curr)

            if mismatch_percent > TOLERANCE_PERCENT:
                has_failures = True
                diff_filename = f"diff_{os.path.basename(current_path)}"
                diff_path = os.path.join(DIFF_DIR, diff_filename)
                if diff_image:
                    diff_image.save(diff_path)
                print(f"  [DISCREPANCIA]   {rel_sub} -> {mismatch_percent:.2f}% de diferencia (Diff guardado en diffs/{diff_filename})")
            else:
                print(f"  [COINCIDENCIA]   {rel_sub} -> {mismatch_percent:.2f}% [ OK ]")

    print("\n" + "=" * 80)
    if has_failures:
        print("  ESTADO REGRESION VISUAL: [ DIFERENCIAS DETECTADAS ]")
        print("  Revisa las diferencias en docs/visual_snapshots/diffs/")
        print("  Si los cambios son intencionales por una mejora de diseño, ejecuta:")
        print("      python scripts/compare_visual_snapshots.py --update-baseline")
        print("=" * 80)
        sys.exit(1)
    else:
        print("  ESTADO REGRESION VISUAL: [ OK ] - COINCIDENCIA CON LA LINEA BASE")
        print("=" * 80)
        sys.exit(0)


if __name__ == "__main__":
    main()

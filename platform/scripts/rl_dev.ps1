<#
.SYNOPSIS
    Script de comandos útiles y automatización de validaciones para RL Catalog.
.DESCRIPTION
    Permite ejecutar con un solo clic o copiar comandos directos para:
    - Tests de API REST
    - Tests funcionales del Portal/Site
    - Captura visual Playwright (96 pantallas Desktop y Mobile)
    - Auditoría y actualización de línea base visual
    - Apertura de la galería web index.html
    - Chequeo de integridad y migraciones Django
.EXAMPLE
    .\scripts\rl_dev.ps1             # Muestra menú interactivo
    .\scripts\rl_dev.ps1 api         # Ejecuta tests de API
    .\scripts\rl_dev.ps1 portal      # Ejecuta tests de Portal/Site
    .\scripts\rl_dev.ps1 visual      # Captura visual Playwright completa
    .\scripts\rl_dev.ps1 baseline    # Actualiza línea base visual
    .\scripts\rl_dev.ps1 diff        # Compara regresión visual
    .\scripts\rl_dev.ps1 gallery     # Abre la galería interactiva en el navegador
    .\scripts\rl_dev.ps1 check       # Chequeo de integridad Django
#>

param (
    [string]$Action = ""
)

$PYTHON = ".\.venv\Scripts\python.exe"

function Show-Header {
    Clear-Host
    Write-Host "================================================================================" -ForegroundColor Cyan
    Write-Host "                 RL CATALOG - COMANDOS UTILES DE DESARROLLO                " -ForegroundColor Yellow
    Write-Host "================================================================================" -ForegroundColor Cyan
}

function Run-CommandSafely($Title, $Cmd, $Color = "Green") {
    Write-Host "`n>>> [$Title]" -ForegroundColor $Color
    Write-Host "Comando: $Cmd`n" -ForegroundColor DarkGray
    Invoke-Expression $Cmd
}

if ($Action -ne "") {
    switch ($Action.ToLower()) {
        "api" {
            Run-CommandSafely "Tests Aislados de API REST" "$PYTHON scripts/run_api_tests.py"
            exit
        }
        "portal" {
            Run-CommandSafely "Tests Funcionales Portal/Site" "$PYTHON scripts/run_portal_tests.py"
            exit
        }
        "visual" {
            Run-CommandSafely "Captura Visual Playwright (96 Pantallas)" "$PYTHON scripts/capture_visual_snapshots.py"
            exit
        }
        "baseline" {
            Run-CommandSafely "Actualizar Línea Base Visual Oficial" "$PYTHON scripts/compare_visual_snapshots.py --update-baseline"
            exit
        }
        "diff" {
            Run-CommandSafely "Auditar Regresión Visual contra Línea Base" "$PYTHON scripts/compare_visual_snapshots.py"
            exit
        }
        "gallery" {
            Write-Host "`n>>> Abriendo Galería Visual en el Navegador..." -ForegroundColor Magenta
            Start-Process "docs/visual_snapshots/index.html"
            exit
        }
        "check" {
            Run-CommandSafely "Chequeo de Integridad Django" "$PYTHON manage.py check"
            Run-CommandSafely "Chequeo de Migraciones" "$PYTHON manage.py makemigrations --check --dry-run"
            exit
        }
        "server" {
            Run-CommandSafely "Iniciando Servidor de Desarrollo" "$PYTHON manage.py runserver 127.0.0.1:8000"
            exit
        }
        default {
            Write-Host "Opción desconocida: $Action" -ForegroundColor Red
        }
    }
}

# Menú interactivo por defecto si no se pasa parámetro
while ($true) {
    Show-Header
    Write-Host "Selecciona la acción a ejecutar (o presiona 'Q' para salir):`n" -ForegroundColor White
    Write-Host "  [1] Ejecutar Tests de API REST               ($PYTHON scripts/run_api_tests.py)" -ForegroundColor Green
    Write-Host "  [2] Ejecutar Tests de Portal/Site            ($PYTHON scripts/run_portal_tests.py)" -ForegroundColor Green
    Write-Host "  [3] Capturar Pantallas Visuales Playwright   ($PYTHON scripts/capture_visual_snapshots.py)" -ForegroundColor Yellow
    Write-Host "  [4] Auditar Regresión Visual (Comparar)      ($PYTHON scripts/compare_visual_snapshots.py)" -ForegroundColor Cyan
    Write-Host "  [5] Actualizar Línea Base Visual             ($PYTHON scripts/compare_visual_snapshots.py --update-baseline)" -ForegroundColor Magenta
    Write-Host "  [6] Abrir Galería Visual Interactiva (HTML)  (Start-Process docs/visual_snapshots/index.html)" -ForegroundColor Blue
    Write-Host "  [7] Chequeo de Integridad Django (check)     ($PYTHON manage.py check)" -ForegroundColor White
    Write-Host "  [8] Iniciar Servidor de Desarrollo           ($PYTHON manage.py runserver 127.0.0.1:8000)" -ForegroundColor White
    Write-Host "  [Q] Salir`n" -ForegroundColor DarkGray

    $choice = Read-Host "Ingresa tu opción [1-8 o Q]"
    
    switch ($choice.ToUpper()) {
        "1" { Run-CommandSafely "Tests Aislados de API REST" "$PYTHON scripts/run_api_tests.py" }
        "2" { Run-CommandSafely "Tests Funcionales Portal/Site" "$PYTHON scripts/run_portal_tests.py" }
        "3" { Run-CommandSafely "Captura Visual Playwright" "$PYTHON scripts/capture_visual_snapshots.py" }
        "4" { Run-CommandSafely "Auditar Regresión Visual" "$PYTHON scripts/compare_visual_snapshots.py" }
        "5" { Run-CommandSafely "Actualizar Línea Base" "$PYTHON scripts/compare_visual_snapshots.py --update-baseline" }
        "6" { 
            Write-Host "`nAbriendo Galería..." -ForegroundColor Magenta
            Start-Process "docs/visual_snapshots/index.html"
        }
        "7" { 
            Run-CommandSafely "Chequeo Django" "$PYTHON manage.py check"
            Run-CommandSafely "Chequeo Migraciones" "$PYTHON manage.py makemigrations --check --dry-run"
        }
        "8" { Run-CommandSafely "Servidor Django" "$PYTHON manage.py runserver 127.0.0.1:8000" }
        "Q" { 
            Write-Host "`nSaliendo..." -ForegroundColor DarkGray
            break 
        }
        default { Write-Host "`nOpción inválida." -ForegroundColor Red }
    }

    Write-Host "`nPresiona Enter para continuar..." -ForegroundColor DarkGray
    [void][System.Console]::ReadLine()
}

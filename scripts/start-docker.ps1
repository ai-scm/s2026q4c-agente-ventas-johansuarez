$ErrorActionPreference = "Stop"

Push-Location (Join-Path $PSScriptRoot "..")

try {
    Write-Host "========================================"
    Write-Host "   AGENTE DE ANALISIS DE VENTAS"
    Write-Host "========================================"

    if (-not (Test-Path ".env")) {
        throw "No existe el archivo .env. Configuralo antes de continuar."
    }

    Write-Host "`n[1/4] Construyendo la imagen..."

    docker compose build app

    if ($LASTEXITCODE -ne 0) {
        throw "Error al construir la imagen."
    }

    Write-Host "`n[2/4] Verificando la base de datos..."

    if (-not (Test-Path "data/ventas.db")) {
        docker compose run --rm --no-deps app python -m src.database.setup

        if ($LASTEXITCODE -ne 0) {
            throw "Error al inicializar la base de datos."
        }
    }
    else {
        Write-Host "La base de datos ya existe."
    }

    Write-Host "`n[3/4] Iniciando DBHub..."

    docker compose up -d --wait dbhub

    if ($LASTEXITCODE -ne 0) {
        throw "Error al iniciar DBHub."
    }

    Write-Host "`n[4/4] Iniciando el agente..."

    docker compose run --rm app

    if ($LASTEXITCODE -ne 0) {
        throw "Error durante la ejecucion del agente."
    }
}
finally {
    Pop-Location
}
# Agente de análisis de ventas - Johan Suarez

## Descripción

Agente inteligente especializado en el análisis de datos de ventas de una empresa que vende productos tecnológicos en Colombia.

El proyecto permite realizar consultas en lenguaje natural sobre una base de datos SQL, interpretar los resultados, generar tablas y gráficos, y exportar información en archivos CSV y Excel.

El agente utiliza Amazon Bedrock como proveedor del modelo de lenguaje, LangChain y LangGraph como frameworks de orquestación, y Model Context Protocol (MCP) para interactuar con la base de datos mediante DBHub.

## Objetivos

- Implementar un agente capaz de interpretar preguntas en lenguaje natural.
- Generar y ejecutar consultas SQL dinámicamente.
- Integrar herramientas externas mediante MCP.
- Seleccionar y combinar herramientas según la intención del usuario.
- Mantener el contexto entre interacciones.

## Funcionalidades

- Consultas de ventas en lenguaje natural.
- Generación dinámica de consultas SQL.
- Exploración del esquema de la base de datos.
- Presentación de resultados mediante tablas en la terminal.
- Generación de gráficos de barras, barras horizontales, líneas y circulares.
- Exportación de resultados en CSV y Excel.
- Memoria conversacional durante la sesión.
- Reutilización de resultados SQL entre diferentes herramientas.
- Gestión segura de nombres y rutas de archivos.
- Restricción de las operaciones SQL a consultas de lectura.

## Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python 3.14 | Lenguaje principal de desarrollo. |
| Amazon Bedrock | Acceso al modelo de lenguaje Amazon Nova. |
| LangChain | Implementación del agente y sus herramientas. |
| LangGraph | Orquestación, estado y memoria conversacional. |
| MCP | Protocolo de comunicación con herramientas externas. |
| DBHub | Servidor MCP para el acceso a la base de datos. |
| SQLite | Almacenamiento de los datos de ventas. |
| Pandas | Procesamiento y exportación de datos. |
| OpenPyXL | Generación de archivos Excel. |
| Matplotlib | Generación de gráficos. |
| Rich | Presentación de tablas en la terminal. |
| Pytest | Pruebas automatizadas. |
| Docker y Docker Compose | Empaquetamiento y ejecución de servicios. |
| Git y GitHub | Control de versiones y gestión del desarrollo. |

## Arquitectura

El proyecto utiliza una arquitectura modular que separa la lógica del agente, la conexión con servicios externos, el acceso a los datos y las herramientas de procesamiento.

```mermaid
flowchart TD
    U[Usuario]
    B[Amazon Bedrock - Amazon Nova]

    subgraph Docker["Docker Compose"]
        subgraph APP["Contenedor app"]
            CLI[Interfaz CLI]
            A[Agente LangChain / LangGraph]
            M[Estado y memoria conversacional]
            C[Cliente MCP]
            T[Herramientas locales]

            CLI <--> A
            A <--> M
            A <--> C
            A <--> T
            T --> M
        end

        subgraph DBH["Contenedor dbhub"]
            MCP[Servidor MCP - DBHub]
            SQL[Herramientas SQL]

            MCP <--> SQL
        end

        C <-->|Streamable HTTP| MCP
    end

    subgraph HOST["Sistema de archivos local"]
        DB[(SQLite - ventas.db)]
        O[Archivos CSV, Excel y PNG]
    end

    U <--> CLI
    A <--> B
    SQL -->|Solo lectura| DB
    T --> O
```

### Flujo de funcionamiento

1. El usuario introduce una pregunta mediante la interfaz CLI.
2. El agente utiliza Amazon Bedrock para interpretar la intención de la solicitud.
3. El modelo selecciona las herramientas necesarias y genera una consulta SQL cuando corresponde.
4. El cliente MCP comunica la solicitud al servidor DBHub.
5. DBHub ejecuta la consulta sobre SQLite y devuelve los resultados.
6. LangGraph conserva los resultados originales dentro del estado del agente.
7. El agente selecciona las herramientas locales necesarias para presentar, representar o exportar los datos.
8. La aplicación muestra la respuesta y los artefactos generados.

La selección de herramientas se realiza mediante Tool Calling, sin depender de reglas basadas en palabras clave para interpretar las consultas del usuario.

## Estructura del proyecto

```text
.
├── config/
│   └── dbhub.toml
├── data/
│   └── ventas.csv
├── outputs/
├── scripts/
│   ├── check_bedrock.py
│   ├── check_mcp.py
│   ├── check_tool_calling.py
│   └── start-docker.ps1
├── src/
│   ├── agent/
│   │   ├── agent.py
│   │   ├── model.py
│   │   └── prompts.py
│   ├── connectors/
│   │   └── mcp_client.py
│   ├── database/
│   │   ├── generate_data.py
│   │   ├── schema.sql
│   │   └── setup.py
│   └── tools/
│       ├── charts.py
│       ├── exports.py
│       ├── paths.py
│       ├── results.py
│       └── tables.py
├── tests/
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
├── main.py
├── requirements.txt
└── README.md
```

## Base de datos

El proyecto utiliza una base de datos SQLite con 1.000 registros ficticios de ventas de productos tecnológicos, correspondientes al periodo comprendido entre enero y octubre de 2026.

Las ventas se distribuyen entre las sedes de Bogotá, Medellín y Cali.

### Tabla `ventas`

| Columna | Tipo | Descripción |
|---|---|---|
| id | INTEGER | Identificador de la venta. |
| vendedor | TEXT | Nombre del vendedor. |
| sede | TEXT | Ciudad donde se realizó la venta. |
| producto | TEXT | Producto vendido. |
| cantidad | INTEGER | Número de unidades vendidas. |
| precio | INTEGER | Precio unitario en COP. |
| fecha | TEXT | Fecha de la venta. |

Los datos originales se encuentran en `data/ventas.csv`. La base de datos se genera mediante `src/database/setup.py` y no se incluye en el control de versiones.

## Configuración

### Requisitos

Para ejecutar el proyecto mediante Docker se necesita:

- Git.
- Docker y Docker Compose.
- Credenciales válidas de Amazon Bedrock.
- Acceso a un modelo compatible con Tool Calling.

### Clonar el repositorio

Clonar el repositorio desde GitHub y acceder al directorio del proyecto.

### Variables de entorno

Crear un archivo `.env` a partir de `.env.example`.

En PowerShell:

```powershell
Copy-Item .env.example .env
```

Configurar las siguientes variables:

```dotenv
AWS_BEARER_TOKEN_BEDROCK=
AWS_DEFAULT_REGION=
BEDROCK_MODEL_ID=
MCP_SERVER_URL=http://127.0.0.1:8080/mcp
```

| Variable | Descripción |
|---|---|
| AWS_BEARER_TOKEN_BEDROCK | API Key de Amazon Bedrock. |
| AWS_DEFAULT_REGION | Región de AWS utilizada. |
| BEDROCK_MODEL_ID | Identificador del modelo de lenguaje. |
| MCP_SERVER_URL | Dirección del servidor MCP. |

Docker Compose sobrescribe automáticamente la dirección del servidor MCP para utilizar la red interna de los contenedores.

## Ejecución mediante Docker

### Arranque automatizado en Windows

El proyecto incluye un script PowerShell que automatiza la construcción de la imagen, la inicialización de SQLite y el arranque de los servicios.

```powershell
.\scripts\start-docker.ps1
```

La base de datos únicamente se inicializa cuando no existe, evitando reemplazar los registros en cada ejecución.

### Arranque manual

Construir la imagen de la aplicación:

```bash
docker compose build app
```

Si la base de datos todavía no existe, inicializarla:

```bash
docker compose run --rm --no-deps app python -m src.database.setup
```

Iniciar el servidor MCP:

```bash
docker compose up -d --wait dbhub
```

Ejecutar el agente:

```bash
docker compose run --rm app
```

### Detener la aplicación

Escribir `salir` en la interfaz CLI y ejecutar:

```bash
docker compose down
```

Los archivos generados y la base de datos permanecen almacenados en el sistema de archivos local mediante bind mounts.

## Ejecución local sin Docker

Para ejecutar el proyecto directamente se necesita Python 3.14 y una versión de Node.js compatible con DBHub.

Crear y activar un entorno virtual en Windows:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

Inicializar la base de datos si todavía no existe:

```powershell
python -m src.database.setup
```

Ejecutar DBHub en una terminal:

```powershell
npx.cmd -y @bytebase/dbhub@latest --transport http --host 127.0.0.1 --port 8080 --config ./config/dbhub.toml
```

Desde una segunda terminal, con el entorno virtual activado:

```powershell
python main.py
```

## Herramientas del agente

El agente dispone de herramientas externas proporcionadas mediante MCP y herramientas locales implementadas en Python.

### Herramientas MCP

| Herramienta | Responsabilidad |
|---|---|
| search_objects | Explorar la estructura de la base de datos. |
| execute_sql | Ejecutar consultas SQL de lectura. |

### Herramientas locales

| Herramienta | Responsabilidad |
|---|---|
| show_table | Presentar los resultados mediante tablas. |
| export_csv | Generar archivos CSV. |
| export_excel | Generar archivos Excel. |
| generate_chart | Generar gráficos PNG. |

Las herramientas locales recuperan los resultados originales de las consultas mediante el estado de LangGraph y ToolRuntime.

Esto evita que el modelo tenga que reconstruir manualmente los valores para generar archivos o gráficos, reduciendo el riesgo de alterar la información.

## Memoria conversacional

El agente utiliza InMemorySaver de LangGraph para mantener el contexto entre las diferentes interacciones.

Cada conversación se identifica mediante un thread ID, permitiendo reutilizar resultados anteriores y mantener independientes las sesiones.

Ejemplo:

```text
Usuario: Muéstrame los ingresos por sede.

Usuario: Ahora genera un gráfico con esos datos.

Usuario: Guarda también esos resultados en Excel.
```

Comandos disponibles:

| Comando | Acción |
|---|---|
| /nuevo | Iniciar una conversación independiente. |
| salir | Finalizar la aplicación. |

La memoria conversacional se almacena temporalmente en RAM y no persiste después de cerrar la aplicación.

## Ejemplos de uso

### Consultas de análisis

- ¿Cuáles son los cinco productos más vendidos en Medellín?
- ¿Qué vendedor generó mayores ingresos en Bogotá?
- ¿Cuál fue el mes con mayores ingresos?
- Compara las ventas de las diferentes sedes.

### Visualización

- Genera un gráfico de barras con los ingresos por vendedor.
- Representa la evolución mensual de los ingresos.
- Muéstrame la participación porcentual de cada sede.

### Exportación

- Guarda los ingresos por vendedor en un archivo CSV.
- Exporta los cinco productos más vendidos en Excel.
- Muéstrame una tabla, genera un gráfico y guarda los mismos resultados en Excel.

## Archivos generados

Los archivos se almacenan automáticamente en las siguientes carpetas:

```text
outputs/
├── files/
│   ├── resultado.csv
│   └── resultado.xlsx
└── charts/
    └── resultado.png
```

Cada archivo incorpora un identificador único para reducir el riesgo de sobrescritura.

Los resultados generados están excluidos del control de versiones.

## Pruebas automatizadas

El proyecto utiliza Pytest para verificar los diferentes componentes de la aplicación:

- Generación de datos e inicialización de SQLite.
- Configuración del cliente MCP.
- Integración con Amazon Bedrock mediante mocks.
- Creación y ejecución del agente.
- Recuperación de resultados SQL.
- Generación de tablas, gráficos y archivos.
- Persistencia temporal y aislamiento conversacional.

### Ejecutar pruebas localmente

```powershell
python -m pytest -v
```

Para incluir las pruebas de integración MCP, con DBHub ejecutándose:

```powershell
$env:RUN_MCP_INTEGRATION = "1"

python -m pytest -v
```

### Ejecutar pruebas mediante Docker

```bash
docker compose run --rm app python -m pytest -v
```

Incluyendo las pruebas de integración MCP:

```bash
docker compose run --rm -e RUN_MCP_INTEGRATION=1 app python -m pytest -v
```

### Verificación de servicios

```bash
docker compose run --rm app python -m scripts.check_mcp

docker compose run --rm app python -m scripts.check_bedrock

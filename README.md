# InsightFlow AI Backend

Backend profesional para analisis de ventas retail con FastAPI, PostgreSQL, pandas y OpenAI. El servicio recibe archivos Excel de ventas, valida la estructura, calcula metricas de negocio y genera insights avanzados con IA a partir de datos agregados.

## Problema de negocio

En retail, los equipos comerciales suelen tener datos de ventas dispersos en archivos operativos, pero no un flujo estandar para convertirlos en decisiones accionables. Este backend resuelve ese problema al transformar un Excel de ventas en:

- metricas listas para dashboard
- riesgos operativos detectables temprano
- insights avanzados basados en IA
- recomendaciones accionables para negocio

## Que hace el sistema

- Recibe un archivo Excel via `POST /upload`
- Valida columnas obligatorias y estructura
- Limpia datos tabulares basicos con `pandas`
- Calcula metricas clave de negocio
- Genera un resumen ejecutivo, insights no triviales y recomendaciones con OpenAI
- Devuelve `filterable_data` con todas las filas procesadas para dashboards interactivos
- Persiste cada analisis en PostgreSQL
- Expone un endpoint `GET /health` para estado del servicio

## Arquitectura

Se usa arquitectura hexagonal con DDD simplificado para separar negocio, orquestacion, adaptadores y API.

```text
          +-----------------------------+
          |        FastAPI REST         |
          |   /upload   /health         |
          +-------------+---------------+
                        |
                        v
          +-----------------------------+
          |        Application          |
          |  ProcessSalesUploadUseCase  |
          |   CheckHealthUseCase        |
          +-------------+---------------+
                        |
         +--------------+--------------+
         |                             |
         v                             v
+--------------------+      +------------------------+
|       Domain       |      |     Ports/Contracts    |
| SalesMetrics       |<---->| ExcelProcessorPort     |
| AIInsights         |      | InsightGeneratorPort   |
| AnalysisResult     |      | AnalysisRepositoryPort |
| RetailMetricsCalc  |      | HealthRepositoryPort   |
+--------------------+      +------------------------+
         |                             |
         +--------------+--------------+
                        |
                        v
          +-----------------------------+
          |       Infrastructure        |
          | pandas Excel processor      |
          | OpenAI Responses adapter    |
          | SQLAlchemy + PostgreSQL     |
          +-----------------------------+
```

### Capas

- `domain`: modelos de negocio y logica de metricas
- `application`: casos de uso y puertos
- `infrastructure`: adaptadores concretos para pandas, OpenAI y PostgreSQL
- `interfaces`: API REST con FastAPI
- `core`: configuracion, logging, excepciones y formato de respuesta

## Por que PostgreSQL

Se eligio PostgreSQL porque el dominio necesita consistencia, estructura y capacidad de evolucionar hacia analitica mas compleja sin perder integridad.

Ventajas de usar una base relacional en este contexto:

- Permite guardar historico de analisis con identificadores, timestamps y trazabilidad
- Facilita futuras relaciones con usuarios, dashboards, reportes programados o auditoria
- Soporta transacciones y restricciones, utiles cuando el backend crezca
- Ofrece buen soporte para consultas analiticas y campos `JSONB` para resultados enriquecidos

En este proyecto se persiste cada corrida en la tabla `analysis_runs`, guardando el nombre del archivo, timestamp y el payload estructurado del resultado.

## Modelo de datos y tablas

El modelo actual es deliberadamente simple: cada carga procesada genera una corrida de analisis persistida. Esto deja trazabilidad, auditoria basica y una base clara para futuras extensiones como usuarios, dashboards guardados o historico comparativo.

### Tabla `analysis_runs`

Tabla principal del sistema para registrar cada procesamiento de Excel.

| Campo              | Tipo                         | Descripcion                                                 |
| ------------------ | ---------------------------- | ----------------------------------------------------------- |
| `id`             | `INTEGER`                  | Identificador autoincremental de la corrida                 |
| `filename`       | `VARCHAR(255)`             | Nombre del archivo Excel recibido                           |
| `result_payload` | `JSONB`                    | Resultado estructurado del analisis con metricas e insights |
| `created_at`     | `TIMESTAMP WITH TIME ZONE` | Fecha y hora de procesamiento                               |

### Estructura funcional de `result_payload`

El campo `result_payload` almacena:

- `metrics`: ventas agregadas, margenes, crecimiento mensual, alertas de stock e impacto de descuentos
- `insights`: resumen ejecutivo, insights clave y recomendaciones generadas por OpenAI

### Justificacion del modelo relacional

Aunque el resultado analitico final se guarda como `JSONB`, la base sigue siendo relacional porque:

- la corrida de analisis es una entidad de negocio identificable y auditable
- el sistema necesita integridad y trazabilidad temporal
- PostgreSQL permite combinar columnas tipadas con `JSONB` sin perder consistencia
- escalar a relaciones futuras como usuarios, organizaciones o dashboards compartidos es directo

En otras palabras, PostgreSQL aporta estructura para el nucleo transaccional y flexibilidad para el payload analitico.

## Uso de IA en el sistema

La IA no recibe el dataset completo. Solo consume metricas agregadas calculadas por el backend. Esta decision reduce costo, mejora privacidad y fuerza a que el analisis se centre en interpretacion de negocio en vez de describir filas.

La integracion con OpenAI:

- usa la API `Responses`
- solicita salida estructurada en JSON schema
- genera:
  - `summary`
  - `key_insights`
  - `recommendations`
- evita respuestas triviales con un prompt orientado a:
  - causas probables
  - patrones relevantes
  - riesgos
  - acciones concretas

## Metricas calculadas

El backend calcula, como minimo:

- ventas totales
- ventas por region
- ventas por categoria
- ventas por canal
- margen total
- margen por categoria
- crecimiento mensual
- productos con stock bajo o cero
- impacto de descuentos

Nota: para alertas de stock bajo se usa un umbral operativo de `<= 10` unidades.

## Modelo de respuesta para dashboards interactivos

La respuesta de `POST /upload` es hibrida:

- `metrics`: resumen listo para vista rapida
- `insights`: lectura ejecutiva y recomendaciones
- `filterable_data`: todas las filas procesadas, sin agrupar, para filtros dinamicos reales en frontend

El frontend puede usar `filterable_data` para recalcular ventas por region, categoria, canal, margen y crecimiento mensual despues de aplicar filtros como `region`, `categoria` o `canal`.

## Estructura del proyecto

```text
app/
  application/
    ports/
    use_cases/
  core/
  domain/
    models/
    services/
  infrastructure/
    ai/
    persistence/
    processing/
  interfaces/
    api/
      routes/
  main.py
.env.example
.gitignore
requirements.txt
README.md
```

## Variables de entorno

Crear un archivo `.env` a partir de `.env.example`.

```env
APP_NAME=InsightFlow AI Backend
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO

DB_HOST=localhost
DB_PORT=5432
DB_NAME=insightflow
DB_USER=postgres
DB_PASSWORD=postgres

OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-5.4
OPENAI_REASONING_EFFORT=medium
OPENAI_INSIGHTS_CACHE_TTL_SECONDS=300

UPLOAD_RATE_LIMIT=5
UPLOAD_RATE_WINDOW_SECONDS=60
MAX_UPLOAD_FILE_SIZE_BYTES=5242880
MAX_UPLOAD_ROWS=1000

CORS_ALLOW_ORIGINS=http://localhost:3000
CORS_ALLOW_METHODS=*
CORS_ALLOW_HEADERS=*
CORS_ALLOW_CREDENTIALS=false
```

## Como correr el proyecto en local

### 1. Crear la base de datos

Asegura una instancia local de PostgreSQL y crea la base:

```sql
CREATE DATABASE insightflow;
```

### 2. Crear entorno virtual e instalar dependencias

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configurar variables

```powershell
Copy-Item .env.example .env
```

Completa los valores reales, en especial `OPENAI_API_KEY`.

### 4. Ejecutar el servidor

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Al iniciar, la aplicacion crea automaticamente las tablas necesarias en PostgreSQL.

## Endpoints

### GET /health

Retorna el estado del servicio y de la base de datos.

### POST /upload

Recibe un archivo Excel de ventas y devuelve metricas mas insights generados por IA.

#### Ejemplo de request

```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@ventas_retail.xlsx"
```

#### Columnas esperadas en el Excel

`fecha, region, tienda, canal, categoria, producto, ventas, unidades, costo, cliente_tipo, campana, descuento, stock_disponible, mes, margen`

La validacion es estricta en dos niveles:

- tipo de archivo: solo se aceptan `.xlsx` y `.xls`
- esquema: deben existir todas las columnas requeridas

Si el archivo no cumple, la API corta el flujo antes de procesar y devuelve error claro sin usar datos dummy.

## Formato de respuestas

### Respuesta exitosa

```json
{
  "success": true,
  "data": {
    "metrics": {
      "total_sales": 154320.75,
      "sales_by_region": {
        "Lima": 82340.15,
        "Norte": 42000.30
      },
      "sales_by_category": {
        "Electro": 68320.10,
        "Moda": 51220.40
      },
      "sales_by_channel": {
        "Online": 93210.50,
        "Tienda": 61110.25
      },
      "total_margin": 38210.45,
      "margin_by_category": {
        "Electro": 18120.25,
        "Moda": 13300.15
      },
      "monthly_growth": [
        {
          "month": "2026-01",
          "sales": 45120.0,
          "growth_rate": null
        },
        {
          "month": "2026-02",
          "sales": 52300.5,
          "growth_rate": 15.92
        }
      ],
      "low_stock_products": [
        {
          "product": "Smart TV 50",
          "region": "Lima",
          "store": "Miraflores",
          "stock_available": 4.0
        }
      ],
      "discount_impact": [
        {
          "discount_range": "0-10%",
          "total_sales": 58120.45,
          "average_margin": 22.1
        }
      ]
    },
    "insights": {
      "summary": "La demanda crece en online, pero parte del crecimiento convive con presion de margen y riesgos de reposicion.",
      "key_insights": [
        "El crecimiento mensual parece concentrarse en categorias con descuentos crecientes, lo que sugiere adquisicion de volumen con presion sobre rentabilidad.",
        "La combinacion de alto peso online y alertas de stock bajo expone riesgo de quiebre en productos de alta rotacion.",
        "La dispersion de margen por categoria sugiere mezcla comercial desbalanceada y posible subsidio cruzado entre lineas."
      ],
      "recommendations": [
        "Revisar pricing y elasticidad en categorias con mayor crecimiento pero menor margen promedio.",
        "Priorizar reposicion de SKUs criticos en tiendas y regiones con stock menor o igual a 10.",
        "Separar campanas de volumen y campanas de margen para medir su impacto real por canal."
      ]
    },
    "filterable_data": [
      {
        "fecha": "2026-02-18",
        "region": "Lima",
        "tienda": "Miraflores",
        "canal": "Online",
        "categoria": "Electro",
        "producto": "Smart TV 50",
        "ventas": 2499.9,
        "unidades": 1.0,
        "costo": 1850.0,
        "cliente_tipo": "Frecuente",
        "campaña": "Hot Sale",
        "descuento": 10.0,
        "stock_disponible": 4.0,
        "mes": "2026-02",
        "margen": 649.9
      }
    ]
  },
  "message": "Procesamiento exitoso"
}
```

### Respuesta de error

```json
{
  "success": false,
  "error": {
    "code": "INVALID_SCHEMA",
    "message": "El archivo no contiene las columnas requeridas",
    "detail": "region, margen"
  }
}
```

### Error por tipo de archivo invalido

```json
{
  "success": false,
  "error": {
    "code": "INVALID_FILE_TYPE",
    "message": "El archivo debe ser un Excel valido (.xlsx o .xls)"
  }
}
```

## Seguridad y proteccion del sistema

El backend incorpora controles explicitos para evitar abuso del endpoint `/upload` y reducir consumo innecesario de recursos costosos.

### Rate limiting por IP

- se limita `POST /upload` a `5` solicitudes por minuto por direccion IP
- si una IP excede ese umbral, la API responde `RATE_LIMIT_EXCEEDED`
- esto reduce abuso accidental o intencional del servicio

### Validacion de tamano de archivo

- el backend rechaza archivos mayores a `5 MB`
- el corte ocurre antes de intentar leer el Excel o procesar el contenido
- si el archivo excede el limite, la API responde `FILE_TOO_LARGE`

### Limite de filas

- el backend permite hasta `1000` filas utiles por archivo
- si el dataset supera ese umbral, el flujo se corta antes de mapear registros de dominio
- si se supera el limite, la API responde `TOO_MANY_ROWS`

### Control del uso de OpenAI

- OpenAI solo se ejecuta despues de pasar validacion de archivo, lectura del Excel, validacion de esquema y calculo de metricas
- si una carga falla antes, nunca se invoca la API de OpenAI
- para evitar llamadas repetidas sobre las mismas metricas agregadas, se aplica una cache corta en memoria por payload analitico
- si OpenAI falla en un cache miss, el sistema devuelve error claro y no usa fallback silencioso

## Consideraciones de diseño

- No se usan fallbacks silenciosos
- No se generan datos dummy cuando falla OpenAI, PostgreSQL o el procesamiento del archivo
- Se usan type hints en toda la base
- El contrato de salida es consistente para facilitar consumo desde frontend
- La IA trabaja sobre metricas agregadas, no sobre el Excel completo

## Como se utilizo IA durante el desarrollo

Durante el desarrollo se uso IA como apoyo de ingenieria para:

- refinar el prompt analitico orientado a insights no triviales
- definir un contrato JSON estricto para respuestas de OpenAI
- revisar consistencia de la arquitectura hexagonal
- acelerar documentacion tecnica y claridad de decisiones

La implementacion final mantiene control explicito del flujo, validaciones, manejo de errores y persistencia dentro del backend.

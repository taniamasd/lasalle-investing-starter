# Documentación del proyecto LaSalle Investing

## 1. Resumen

Este proyecto implementa un sistema básico de análisis y selección de acciones como práctica de Sistemas de Big Data. Utiliza un snapshot histórico incluido en el repositorio, lo procesa con PySpark o con un preparador Python de referencia y publica nueve recomendaciones: tres acciones para los horizontes 1W, 1M y 3M.

La alumna es **Tania Maseda** y el universo actual contiene diez empresas: AAPL, MSFT, NVDA, META, GOOGL, AMZN, TSLA, JPM, V y NFLX.

La API no vuelve a calcular ni descargar datos. Lee el artefacto publicado `artifacts/predictions.json`, por lo que las respuestas son persistentes y reproducibles.

## 2. Objetivos

- Conservar datos raw de mercado y su procedencia.
- Construir un Data Lake local organizado en capas raw, clean y curated.
- Aplicar transformaciones y controles de calidad mediante PySpark.
- Generar variables financieras reproducibles.
- Seleccionar las tres acciones más adecuadas para cada horizonte.
- Publicar el resultado mediante una API FastAPI.
- Comparar fuentes financieras y documentar sus ventajas y limitaciones.
- Verificar el comportamiento mediante pruebas automáticas.

## 3. Arquitectura

```text
Proveedor Yahoo Finance
        |
        v
lake/raw/yahoo/<descarga>/
        |
        v
PySpark / prepare.py
        |
        +--> lake/clean/prices.csv
        +--> lake/clean/prices/ (Parquet particionado)
        |
        v
lake/curated/features.csv
        |
        v
publish.py + strategy.py
        |
        v
reports/selection.json
artifacts/predictions.json
        |
        v
API FastAPI
```

### Componentes

| Componente | Función |
|---|---|
| `download.py` | Descarga opcionalmente nuevos JSON desde Yahoo Finance |
| `prepare.py` | Preparador Python de referencia para el snapshot |
| `etl_spark.py` | ETL obligatorio con PySpark para RA1 |
| `strategy.py` | Calcula el score de cada acción |
| `publish.py` | Genera el ranking y conserva el artefacto publicado |
| `app.py` | Expone los resultados mediante FastAPI |
| `common.py` | Utilidades comunes, validación y configuración |
| `test_fallo_controlado.py` | Simula datos nulos sin modificar el raw original |
| `compare_sources.py` | Descarga y estructura precios de Alpha Vantage |
| `sec_edgar.py` | Descarga datos fundamentales de Apple desde SEC EDGAR |

## 4. Fuentes de datos

| Criterio | Yahoo Finance | Alpha Vantage | SEC EDGAR |
|---|---|---|---|
| Datos utilizados | 1.420 cierres diarios de 10 empresas | Serie diaria de AAPL | Company Facts de Apple |
| Cobertura realizada | 142 sesiones por empresa | 100 registros; 81 fechas coincidentes | 609 registros financieros |
| Periodicidad | Diaria | Diaria | Trimestral/anual |
| Autenticación | Sin clave API en la descarga incluida | Clave API mediante `.env` | Sin clave API; User-Agent identificativo |
| Uso | Fuente principal del Data Lake | Validación cruzada de cotizaciones | Contexto fundamental y regulatorio |
| Limitaciones | Acceso web no oficial sujeto a cambios | Cuotas del plan gratuito | No sustituye precios de mercado |

La comparación detallada está en `reports/source_comparison.csv`. Los cierres coincidentes de Yahoo Finance y Alpha Vantage presentan diferencias porcentuales muy pequeñas. SEC EDGAR aporta ingresos, beneficio neto y activos, pero no cotizaciones, por lo que no se utiliza para calcular el ranking.

Los datos de terceros mantienen sus condiciones de uso. Las claves API permanecen fuera del repositorio mediante variables de entorno.

## 5. Data Lake

### 5.1. Raw

La capa raw conserva las respuestas originales:

- `lake/raw/yahoo/20261023T182525773928Z/`: respuestas JSON de las diez empresas.
- `lake/raw/yahoo/20261023T182525773928Z/manifest.json`: URL, hora, ticker, fecha solicitada y SHA-256.
- `lake/raw/sec_edgar/CIK0000320193.json`: respuesta original de Company Facts.

El manifiesto permite comprobar que un fichero raw no ha cambiado accidentalmente.

### 5.2. Clean

La capa clean contiene 1.420 precios válidos, con la forma:

| ticker | date | close |
|---|---|---:|
| AAPL | 2026-04-01 | 255.630005 |
| AAPL | 2026-04-02 | 255.919998 |

Además, PySpark almacena los precios en:

```text
lake/clean/prices/
  year=2026/month=4/
  year=2026/month=5/
  ...
```

### 5.3. Curated

La capa curated contiene una fotografía por empresa:

| ticker | snapshot_date | observations | return_5 | return_20 | return_60 | volatility_20 |
|---|---|---:|---:|---:|---:|---:|
| AAPL | 2026-10-22 | 142 | 0.018187 | 0.036616 | 0.029658 | 0.010517 |
| MSFT | 2026-10-22 | 142 | -0.034036 | 0.046493 | 0.334255 | 0.014361 |

El resultado completo está en `lake/curated/features.csv`. PySpark lo almacena además como Parquet particionado por `snapshot_date`.

## 6. ETL y calidad

El periodo del snapshot va del 1 de abril al 22 de octubre de 2026. Las transformaciones principales son:

1. Validar la huella SHA-256 de cada JSON respecto al manifiesto.
2. Extraer ticker, fecha y cierre.
3. Detectar cierres nulos.
4. Eliminar registros sin cierre.
5. Rechazar fechas no válidas y precios menores o iguales que cero.
6. Comprobar claves únicas `(ticker, date)`.
7. Calcular rendimientos diarios y ventanas de 5, 20 y 60 sesiones.
8. Calcular volatilidad poblacional de 20 sesiones.
9. Exigir al menos 61 sesiones válidas por empresa.
10. Comprobar que todas las empresas comparten la misma fecha de corte.
11. Escribir datos clean y curated.
12. Releer el Parquet y comparar el número de registros.

El resultado actual registrado en `reports/quality.json` es:

| Métrica | Valor |
|---|---:|
| Precios leídos | 1.420 |
| Nulos rechazados | 0 |
| Precios clean | 1.420 |
| Empresas | 10 |
| Fecha de corte | 2026-10-22 |
| Registros releídos desde Parquet | 1.420 |

Además, `test_fallo_controlado.py` modifica una copia temporal para introducir un cierre nulo de AAPL. Detecta exactamente un nulo y conserva intactos los datos originales.

## 7. Estrategia de selección

El ranking se calcula con:

```text
score = rentabilidad_del_horizonte - 0.25 * volatilidad_20
```

| Horizonte | Rentabilidad utilizada |
|---|---|
| 1W | Rentabilidad de 5 sesiones |
| 1M | Rentabilidad de 20 sesiones |
| 3M | Rentabilidad de 60 sesiones |

Para cada horizonte:

1. Se calcula el score de las diez acciones.
2. Se ordenan de mayor a menor score.
3. Los empates se resuelven por ticker alfabético.
4. Se conservan las tres primeras posiciones.

Selección publicada:

| Horizonte | Ranking |
|---|---|
| 1W | 1. V; 2. TSLA; 3. AAPL |
| 1M | 1. V; 2. MSFT; 3. AAPL |
| 3M | 1. MSFT; 2. TSLA; 3. V |

El score es una regla de ordenación técnica y no una probabilidad, consejo financiero ni garantía de rentabilidad.

## 8. API

La API se implementa con FastAPI y lee el artefacto publicado.

| Ruta | Respuesta |
|---|---|
| `/api/predictions` | Alumno, fecha de generación y nueve selecciones |
| `/api/health` | Estado, nombre del alumno y fecha de generación |
| `/docs` | Documentación interactiva Swagger |

Ejecutar localmente:

```bash
uv sync --locked --python 3.11
uv run uvicorn app:app --reload
```

Los endpoints locales son:

- `http://127.0.0.1:8000/api/predictions`
- `http://127.0.0.1:8000/api/health`
- `http://127.0.0.1:8000/docs`

La API usa el fichero `artifacts/predictions.json` por defecto. La variable opcional `PREDICTIONS_FILE` permite sustituir su ubicación.

## 9. Pruebas

La suite incluye seis pruebas principales:

- Universo configurable y resultados reproducibles.
- Detección de empresas o datos ausentes.
- Conservación del último artefacto válido ante errores.
- Persistencia y estabilidad de la respuesta de la API.
- Verificación de integridad SHA-256 del raw.
- Preparación del snapshot incluido sin descarga externa.

Ejecutar:

```bash
uv run pytest -q
```

La integración continua de GitHub Actions sincroniza dependencias, ejecuta las pruebas y vuelve a publicar el artefacto en cada push o pull request.

## 10. Ejecución completa

### Preparador Python

```bash
uv run python prepare.py
uv run python publish.py
uv run pytest -q
```

### ETL con PySpark

```bash
docker compose run --rm etl
uv run python publish.py
```

### API

```bash
uv run uvicorn app:app --reload
```

### Prueba de fallo controlado

```bash
uv run python test_fallo_controlado.py
```

## 11. Despliegue

El repositorio incluye un `Dockerfile` basado en Python 3.11 y una imagen mínima. Para desplegar en un servicio de contenedores se debe:

1. Construir el Dockerfile desde la raíz.
2. Ejecutar Uvicorn escuchando en `0.0.0.0`.
3. Usar el puerto asignado por la plataforma mediante `$PORT`.
4. Mantener `artifacts/predictions.json` dentro de la imagen o de un volumen persistente.
5. Exponer `/api/predictions` sin autenticación.

Vercel no ejecuta directamente este proyecto como un servidor Uvicorn convencional; requiere adaptar FastAPI a una función serverless o utilizar un proveedor de contenedores como Render.

El despliegue público documentado en el README apunta a Render:

- API: `https://lasalle-investing-starter.onrender.com/api/predictions`
- Swagger: `https://lasalle-investing-starter.onrender.com/docs`

## 12. Evidencias entregables

- Configuración del universo: `config.toml`
- Datos raw: `lake/raw/`
- Datos clean: `lake/clean/prices.csv`
- Datos curated: `lake/curated/features.csv`
- Calidad: `reports/quality.json`
- Ranking completo: `reports/selection.json`
- Resultado público: `artifacts/predictions.json`
- Comparación Yahoo/Alpha Vantage: `reports/source_comparison.csv`
- Datos SEC EDGAR: `reports/sec_edgar_aapl.csv`
- Pruebas: `tests/test_starter.py`
- Prueba de fallo controlado: `test_fallo_controlado.py`

## 13. Limitaciones

- El snapshot contiene datos históricos del periodo 2026-04-01 a 2026-10-22 y no se actualiza automáticamente.
- El adaptador Yahoo utiliza un acceso web no oficial.
- El modelo de selección no ha sido entrenado ni validado fuera de la muestra incluida.
- La publicación no representa una recomendación real de inversión.
- En una versión posterior deberían añadirse datos fundamentales temporalmente alineados, división temporal del conjunto y métricas de ML para RA2.

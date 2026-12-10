# Procedencia del snapshot incluido

- Fuente: endpoint chart de Yahoo Finance, respuestas JSON originales.
- Acciones de ejemplo: AAPL, MSFT, NVDA, META, GOOGL, AMZN, TSLA, JPM, V y NFLX.
- Periodo solicitado: 1 de abril a 22 de octubre de 2026, ambos incluidos.
- Frecuencia: sesiones diarias. Se utiliza el campo `indicators.quote.close`.
- Contenido: 1.420 cierres reales; 142 sesiones por acción.
- Originales: `lake/raw/yahoo/<descarga>/*.json`. URL, hora de descarga y SHA-256 en su manifiesto.
- Datos derivados: `lake/clean/prices.csv` y `lake/curated/features.csv`.

Las respuestas se conservan sin alterar. La preparación extrae ticker, fecha y cierre; el ETL reconstruye las tablas y las señales. La fecha de descarga no convierte un valor histórico en una cotización actual.

Este snapshot sirve para que la base funcione al clonarla. No demuestra ausencia de revisiones históricas ni constituye un dataset suficiente para validar ML en los tres horizontes. Para RA2 necesitarás investigar histórico, publicaciones y disponibilidad temporal.

Los datos de terceros mantienen sus condiciones de origen. La licencia del código de este repositorio no concede derechos adicionales sobre datos de proveedores. No añadas claves, cookies o datos de una cuenta personal a las descargas versionadas.

## Comparación de fuentes

| Criterio | Yahoo Finance | Alpha Vantage | SEC EDGAR |
|---|---|---|---|
| Uso en el proyecto | Fuente principal del snapshot histórico | Fuente de contraste para las cotizaciones de AAPL | Fuente complementaria de información financiera |
| Tipo de datos | Cotizaciones diarias | Cotizaciones diarias | Hechos financieros y presentaciones US-GAAP/XBRL |
| Empresa o universo | 10 empresas | AAPL | Apple Inc. |
| Cobertura obtenida | 1.420 cierres; 142 por empresa | 100 registros; 81 fechas coincidentes con Yahoo | 609 registros de ingresos, beneficio neto y activos |
| Periodicidad | Sesiones bursátiles diarias | Sesiones bursátiles diarias | Trimestral o anual, según el informe |
| Autenticación | Sin clave API en el adaptador utilizado | Requiere clave API en `.env` | Sin clave API; requiere User-Agent identificativo |
| Principales límites | Servicio web no oficial y sujeto a cambios | Límites del plan gratuito y cuotas de consulta | Uso razonable y disponibilidad de datos publicados |
| Resultado de la comparación | Es la base principal y conserva las respuestas originales | Cierres de AAPL muy próximos a Yahoo; diferencia porcentual media muy pequeña | No permite reemplazar las cotizaciones; aporta contexto fundamental |
| Evidencia versionada | `lake/raw/yahoo/<descarga>/` y `manifest.json` | `reports/alpha_vantage_aapl.csv` | `lake/raw/sec_edgar/CIK0000320193.json` |

La comparación completa por fecha está en `reports/source_comparison.csv`. Las fuentes de cotización son comparables entre sí; SEC EDGAR no es una fuente de cotizaciones diarias y se utiliza como complemento fundamental y regulatorio.

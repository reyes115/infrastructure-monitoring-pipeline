# Infrastructure Monitoring ETL Pipeline & Analytics (Python, PostgreSQL, Power BI)

An end-to-end Data Engineering and Business Intelligence solution that transforms fragmented daily operational spreadsheets into a centralized PostgreSQL Data Warehouse (**Star Schema**) and an interactive 3-page Power BI dashboard.

## Architecture & Tech Stack
* **Source:** 316+ daily operational Excel sheets with inconsistent schemas, unstructured operator notes, and mixed-format GPS coordinates.
* **ETL & Data Cleaning:** Python (`Pandas`, `re`, `psycopg2`, `python-dotenv`).
* **Data Warehouse:** PostgreSQL (Dockerized) modeled as a **Star Schema** (`fact_node_logs` fact table + `dim_nodes` dimension table).
* **BI & Visualization:** Power BI Desktop (DAX measures, interactive slicers, root-cause analysis, and geospatial mapping).

---

## Key Engineering Challenges Solved

1. **Multi-Sheet Schema Standardization:** Automated ingestion of 316+ daily Excel tabs with inconsistent date formats, shifted column headers, and typo variations into a unified dataset of **237,000+ validated records**.
2. **Business Logic Refinement:** Identified a critical false-positive anomaly where local storage flags (`LOCAL_RECORDING = NO`) artificially dropped availability to 38.6%. Re-engineered the failure logic around shift-based operational check-ins (`CHECK_1`, `CHECK_2`, `CHECK_3`), establishing a true network availability baseline of **85.77%**.
3. **Unstructured Text Categorization:** Built a rule-based classifier in Python to group 13,300+ free-text operator notes into standardized root-cause categories (*Power / Electrical*, *Network / Link*, *Civil Works*, *Hardware / Maintenance*, *Pending*).
4. **Geospatial Data Cleaning:** Parsed and standardized 750 monitoring node coordinates containing mixed formats (Decimal Degrees with N/W hemispheres, Degrees-Minutes-Seconds `DMS`, and missing decimal points) into clean `DOUBLE PRECISION` coordinates.
5. **High-Speed SQL Loading:** Implemented bulk ingestion using PostgreSQL `COPY FROM STDIN` via `psycopg2`, loading 237K+ records in seconds.

---

## Dashboard Overview (Power BI)

* **Page 1 — Executive Availability:** Global KPIs (`% Availability`, `Total Failures`, `Total Records`), chronological monthly trend, regional ranking, and critical node detail table.
* **Page 2 — Root-Cause Analysis:** Breakdown of failure drivers by category and month, revealing seasonal spikes in network/link failures and documenting reporting gaps (`Unspecified` notes).
* **Page 3 — Geospatial Failure Map:** Interactive map connected via Star Schema (`dim_nodes` 1:* `fact_node_logs`) to locate failure clusters by region and failure category.


![Executive Overview](images/01_executive_overview.png)
![Root-Cause Analysis](images/02_root_cause_analysis.jpeg)
![Geospatial Map](images/03_geospatial_heatmap.jpeg)


---

## Repository Structure
```text
├── sql/
│   └── schema.sql            # PostgreSQL Star Schema DDL (dim_nodes & fact_node_logs)
├── .env.example              # Environment variables template
├── .gitignore                # Excludes raw data, .pbix files, and credentials
├── etl_failures.py           # Multi-sheet Excel extraction, cleaning & root-cause classification
├── load_dim_nodes.py         # Regex coordinate parser & dimension table loader
├── load_fact_table.py        # Bulk COPY loader for the fact table
├── requirements.txt          # Python dependencies
└── README.md


## Data Privacy & Anonymization
To protect sensitive operational infrastructure and comply with data privacy standards, original source files, database credentials, and exact geographic coordinates have been excluded from this repository. Table schemas, node identifiers, and visual previews have been anonymized for portfolio demonstration purposes.

--------------------------------------------------------------------------------------------

# Pipeline ETL y Analítica de Monitoreo de Infraestructura (Python, PostgreSQL, Power BI)

Solución integral (*end-to-end*) de Ingeniería de Datos e Inteligencia de Negocios que transforma hojas de cálculo operativas diarias y fragmentadas en un Data Warehouse centralizado en PostgreSQL (**Modelo Estrella**) y un dashboard interactivo de 3 páginas en Power BI.

## Arquitectura y Stack Tecnológico
* **Fuente de datos:** Más de 316 hojas diarias de Excel con esquemas inconsistentes, notas operativas en texto libre y coordenadas GPS en formatos mixtos.
* **ETL y Limpieza de Datos:** Python (`Pandas`, `re`, `psycopg2`, `python-dotenv`).
* **Data Warehouse:** PostgreSQL (en contenedor Docker) modelado en **Esquema Estrella** (tabla de hechos `fact_node_logs` + tabla de dimensión `dim_nodes`).
* **BI y Visualización:** Power BI Desktop (medidas DAX, segmentadores interactivos, análisis de causa raíz y mapeo geoespacial).

---

## Principales Retos de Ingeniería Resueltos

1. **Estandarización de Esquemas Multi-Hoja:** Automatización de la ingesta de más de 316 pestañas diarias de Excel con formatos de fecha variables, encabezados desplazados y errores tipográficos, consolidando **+237,000 registros validados**.
2. **Refinamiento de Reglas de Negocio:** Identificación de un sesgo crítico de falsos positivos donde las alertas de grabación local (`LOCAL_RECORDING = NO`) reducían artificialmente la disponibilidad al 38.6%. Se reestructuró la lógica de fallas con base en los cortes operativos por turno (`CHECK_1`, `CHECK_2`, `CHECK_3`), estableciendo la disponibilidad real de la red en **85.77%**.
3. **Categorización de Texto No Estructurado:** Implementación de un clasificador basado en reglas en Python para agrupar más de 13,300 comentarios libres de operadores en categorías estandarizadas de causa raíz (*Energía / Eléctrico*, *Red / Enlace*, *Obra Civil / Externos*, *Hardware / Mantenimiento*, *Pendiente*).
4. **Limpieza de Datos Geoespaciales:** Extracción y estandarización mediante expresiones regulares (Regex) de 750 coordenadas de nodos en formatos mixtos (grados decimales con hemisferios N/W, grados-minutos-segundos `DMS` y puntos decimales faltantes) a coordenadas limpias de tipo `DOUBLE PRECISION`.
5. **Carga Masiva de Alto Rendimiento en SQL:** Ingesta masiva mediante `COPY FROM STDIN` en PostgreSQL con `psycopg2`, cargando más de 237,000 registros en cuestión de segundos.

---

## Resumen del Dashboard (Power BI)

* **Página 1 — Disponibilidad Ejecutiva:** KPIs globales (`% Disponibilidad`, `Total Fallas`, `Total Registros`), tendencia cronológica mensual, ranking regional y tabla de detalle de nodos críticos.
* **Página 2 — Análisis de Causa Raíz:** Desglose de fallas por categoría y mes, evidenciando picos estacionales en fallas de red/enlace y brechas de documentación en turnos (`Sin Especificar`).
* **Página 3 — Mapa Geoespacial de Fallas:** Mapa interactivo conectado mediante Modelo Estrella (`dim_nodes` 1:* `fact_node_logs`) para localizar concentraciones de fallas por región y categoría.

---

## Estructura del Repositorio
```text
├── sql/
│   └── schema.sql            # DDL del Modelo Estrella en PostgreSQL (dim_nodes y fact_node_logs)
├── .env.example              # Plantilla de variables de entorno
├── .gitignore                # Excluye datos crudos, archivos .pbix y credenciales
├── etl_failures.py           # Extracción multi-hoja, limpieza y clasificación de causas raíz
├── load_dim_nodes.py         # Parser Regex de coordenadas y carga de tabla de dimensión
├── load_fact_table.py        # Carga masiva con COPY para la tabla de hechos
├── requirements.txt          # Dependencias de Python
└── README.md
```

---

## Inicio Rápido

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configurar variables de entorno:**
   Copia `.env.example` a `.env` y completa tus credenciales locales de PostgreSQL y rutas de archivos.
3. **Crear el esquema de base de datos:**
   Ejecuta `sql/schema.sql` en tu instancia de PostgreSQL.
4. **Ejecutar el pipeline:**
   ```bash
   python etl_failures.py
   python load_dim_nodes.py
   python load_fact_table.py
   ```

---

## Privacidad y Anonimización de Datos
Para proteger infraestructura operativa sensible y cumplir con estándares de privacidad de datos, los archivos originales, credenciales de base de datos y coordenadas geográficas exactas han sido excluidos de este repositorio. Los esquemas de tablas, identificadores de nodos y vistas previas visuales han sido anonimizados con fines de demostración de portafolio.
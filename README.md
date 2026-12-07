# Santiago bajo calor

**Observatorio territorial de vulnerabilidad térmica del Gran Santiago · v1.3.0**

Desarrollado por **Felipe Andrés Mancilla Cofré, geógrafo**. Proyecto independiente, exploratorio y reproducible; no es un producto oficial del INE, MINVU ni de los proveedores de datos.

## ¿Qué pregunta responde?

¿Dónde coinciden superficies calientes, población sensible al calor y dificultades de adaptación, y dónde podría ampliarse la cobertura peatonal mediante refugios hipotéticos?

El visor permite explorar indicadores por manzana y comuna, comparar ponderaciones, examinar agrupamientos espaciales y simular hasta cinco ubicaciones propuestas. No pronostica mortalidad, temperatura del aire ni certifica refugios existentes.

## Alcance y resultados

- 40 comunas seleccionadas, 61.805 manzanas urbanas; no equivalen a la huella urbana continua.
- 6.647.769 habitantes censados en el universo de estudio; 44.331 manzanas clasificadas y 6.166.247 habitantes representados por el índice (92,76%).
- 8.009 polígonos de áreas verdes; red OSM de 799.154 nodos, snapshot 2026-11-24.
- PCA exploratorio: seis componentes, 87,20% de varianza explicada; concordancia de Spearman con IVT base 0,9893.
- Moran global KNN8: 0,6331 (p de permutación 0,001). El patrón global persiste en KNN4, KNN12 y KNN8 con límites de distancia. No demuestra causalidad.

## Cómo funciona

Python y Google Earth Engine para el procesamiento; GeoPackage y matrices CSR para los análisis; TypeScript, Vite, MapLibre GL JS, PMTiles y ECharts para el visor. La red peatonal y los análisis especializados se cargan bajo demanda. El simulador compara cobertura previa y propuesta para el mismo umbral, sin sumar dos veces población; la manzana seleccionada solo define el origen de la ruta.

## Ejecución local

Requiere Node.js 22.13+ (se recomienda una versión LTS reciente de la rama 22) y npm. Desde la raíz del proyecto, con la exportación web completa en `public/data/`:

```sh
npm ci
npm test
npm run build
npm audit --omit=dev
npm run preview
```

Los datos binarios y PMTiles deben servirse por HTTP; PMTiles requiere solicitudes por rangos. No abrir index.html directamente. Los archivos de procesamiento originales se conservan fuera del sitio publicado. Véase [metodología](docs/METODOLOGIA.md), [limitaciones](docs/LIMITACIONES.md), [fuentes y licencias](docs/DATA_SOURCES.md) y [guía de lanzamiento](docs/PUBLICACION.md).

## Rendimiento y calidad

Mediciones locales sin caché, no benchmarks universales: transferencia inicial de 115 MB a 8,6 MB (−92,52%) y finalización de solicitudes de 13,70 a 2,89 s (−78,91%) tras adoptar PMTiles. Se observaron respuestas HTTP 206. La V1.3.0 pasó 16 pruebas antes del parche del simulador; repetir la suite completa (17 esperadas) y auditoría tras el parche. Las pruebas funcionales posteriores del usuario mostraron ganancias positivas y rutas plausibles; no equivalen a validación exhaustiva de la red.

## Cómo citar

Mancilla Cofré, F. A. (2026). Santiago bajo calor: observatorio territorial de vulnerabilidad térmica del Gran Santiago (versión 1.3.0) [Aplicación web]. https://famancilla.github.io/santiago-bajo-calor/.

Añadir la URL pública y, si se consulta una versión concreta, su etiqueta o identificador de commit. GitHub puede ofrecer «Cite this repository» mediante `CITATION.cff`. No se ha asignado DOI. Al reutilizar datos o figuras deben reconocerse también los proveedores originales y respetarse sus licencias.

## Capa de áreas verdes

La visualización consulta directamente el MapServer oficial MINVU–INE 2023. No se aloja una copia del GeoJSON. Los indicadores y el simulador conservan el inventario histórico de 8.009 polígonos; la visualización puede diferir si el proveedor actualiza el servicio.

## Licencias

El código propio se distribuye bajo MIT (véase LICENSE). No se otorgan derechos sobre datos de terceros mediante la licencia del código. **No activar el despliegue público hasta resolver la revisión de derechos descrita en DATA_SOURCES.md.**

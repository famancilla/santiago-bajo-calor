# Metodología

## Marco conceptual
El índice adapta el marco exposición–sensibilidad–capacidad adaptativa de Inostroza, Palme y de la Barrera (2016), aplicado a Santiago. No reproduce exactamente su PCA, indicadores o ubicación del NDVI. La revisión sistemática de 2022 muestra diversidad de métodos; el manual OCDE/JRC orienta normalización, ponderación y robustez. Los pesos, umbrales y variables concretos son decisiones propias del proyecto.

## Datos y procesamiento
Unidad: manzana urbana, 40 comunas seleccionadas. Censo 2024, Landsat 8/9 (temperatura superficial mediana y P90), Sentinel-2 (NDVI mediano), veranos diciembre–febrero 2023/24, 2024/25, 2025/26. NDVI=(NIR−rojo)/(NIR+rojo), sin unidad; es un indicador espectral y no una medida directa de sombra. LST mide superficie, no aire. Estadísticas zonales ponderadas por superficie de intersección, umbral de cobertura 80%. EPSG:32719 para operaciones métricas. Conservar el script GEE metropolitano exacto y metadatos de exportación para reproducibilidad; su recuperación completa sigue pendiente.

## Variables y pesos
| Dimensión | Variable | Peso |
|---|---|---:|
| Exposición | LST mediana | 1/6 |
| Exposición | NDVI invertido | 1/6 |
| Sensibilidad | n_edad_60_mas / n_per | 1/9 |
| Sensibilidad | n_edad_0_5 / n_per | 1/9 |
| Sensibilidad | n_discapacidad / n_per (proxy) | 1/9 |
| Déficit adaptativo | n_viv_hacinadas / n_vp_ocupada (proxy) | 1/9 |
| Déficit adaptativo | n_viv_irrecuperables / n_vp_ocupada (proxy) | 1/9 |
| Déficit adaptativo | acceso_min_indice | 1/9 |

Las razones censales se expresan en porcentajes. Se exige denominador positivo y numerador válido entre cero y denominador. El control aritmético no sustituye la validación conceptual del universo elegible de cada variable. Los percentiles de casos completos orientados a mayor vulnerabilidad se agregan por promedio dentro de cada dimensión y luego entre dimensiones. Cortes del modelo base: 40,424809; 47,649876; 53,502189; 59,801017. Los modelos alternativos usan cortes fijos del base en el mapa; el análisis de sensibilidad también compara quintiles propios. No se imputan datos. Los quintiles son relativos, no umbrales sanitarios.

## PCA y robustez
PCA sobre variables normalizadas y estandarizadas, utilizado para obtener ponderaciones exploratorias mediante contribuciones de componentes retenidos. Se retiene el mínimo número de componentes que supera 80% de varianza acumulada: seis (87,20%). Se compara con el modelo equilibrado, así como escenarios 50/25/25 por dimensión. El PCA no estima causalidad ni predice daños sanitarios. Consultar scripts y CSV para reproducir las cargas y pesos.

## Accesibilidad y simulador
Extracto OSM Chile de Geofabrik, snapshot 2026-11-24 21:21:23 UTC. Filtro peatonal explícito walk_pbf_v1, no idéntico a OSMnx. Grafo dirigido y Dijkstra multiorigen invertido en CSR; 4 km/h, margen de red 1.500 m, asociación de nodos destino dentro o a 15 m del área verde y conexión máxima del origen 100 m. Se distinguen conexión lejana, borde incierto y sin ruta. Las entradas no están verificadas.

Para cada umbral T (5, 10 o 15 min), un nuevo beneficiario tiene tiempo estimado al candidato <=T y cobertura anterior conocida fuera de T. Quienes ya disponen de cobertura y quienes tienen cobertura desconocida se informan por separado. El resumen conjunto usa unión de manzanas, no suma directa de candidatos. La selección voraz maximiza ganancia marginal conocida entre hasta cinco puntos propuestos, con objetivo poblacional total o prioritario; no busca el óptimo global de toda la ciudad. La búsqueda diagnóstica de rutas puede exceder el umbral de cobertura (hasta 30 min de red); no altera el beneficio contabilizado. Los recorridos parten del nodo asociado al punto representativo y siguen la red OSM disponible, con conexiones estimadas. No son navegación oficial.

## Estadística espacial
IVT base de 44.331 manzanas. KNN simetrizada sobre puntos representativos, pesos estandarizados por filas, 999 permutaciones y BH-FDR 5% por matriz local. Moran global KNN4=0,6625; KNN8=0,6331; KNN12=0,6124; p=0,001. Con límites de 500 y 1.000 m, Moran KNN8=0,6343 y 0,6337 (60 y 8 islas excluidas respectivamente). Queen exacta deja 43.892 manzanas sin vecinos; solo diagnóstico. LISA distingue HH, LL, HL, LH y no significativo; alto/bajo respecto de media, no quintiles. 1.984 HH coinciden en las tres KNN: intersección descriptiva, no prueba conjunta. El contraste por distancia se realizó para Moran global, no para LISA local.

## Referencias
- Inostroza, L., Palme, M., & de la Barrera, F. (2016). A Heat Vulnerability Index: Spatial Patterns of Exposure, Sensitivity and Adaptive Capacity for Santiago de Chile. https://doi.org/10.1371/journal.pone.0162464
- Revisión sistemática de evaluación de vulnerabilidad térmica urbana (2022). https://doi.org/10.3390/en15196998
- OECD/JRC (2008). Handbook on Constructing Composite Indicators. https://doi.org/10.1787/9789264043466-en
- Anselin, L. (1995). Local Indicators of Spatial Association—LISA. https://doi.org/10.1111/j.1538-4632.1995.tb00338.x
- Jolliffe, I. T., & Cadima, J. (2016). Principal component analysis: a review and recent developments. https://doi.org/10.1098/rsta.2015.0202

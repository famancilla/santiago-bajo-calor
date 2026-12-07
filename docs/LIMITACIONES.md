# Alcance e incertidumbre

- Diagnóstico relativo y exploratorio; sin validación externa de morbilidad, mortalidad o temperatura del aire. No debe utilizarse como pronóstico sanitario ni recomendación de emergencia.
- 17.474 manzanas sin clasificación (15.362 sin población publicable positiva y 2.112 incompletas). No confundir ausencia de datos con vulnerabilidad baja. Cobertura desigual por comuna, especialmente Lampa (42,02% de población representada).
- Denominadores de discapacidad, hacinamiento y vivienda irrecuperable: proxies sujetos a contrastar con el diccionario INE específico de manzana-entidad. No se imputa información ni se intenta identificar personas.
- LST y NDVI son productos agregados temporalmente. Cinco manzanas presentan menos de diez días válidos en promedio espacial de Sentinel-2; revisar. No se estiman sombra ni temperatura atmosférica.
- Acceso potencial a áreas verdes, no refugios certificados. 891 manzanas con tiempos válidos >30 min requieren inspección espacial. La red OSM puede omitir conexiones, accesos y barreras; no modela pendientes, horarios, cruces seguros ni capacidad. Una ruta no encontrada no prueba inexistencia de acceso. El punto representativo no equivale al domicilio de cada habitante.
- Moran global es robusto frente a las cinco configuraciones ensayadas, pero LISA depende de vecindad y potencia estadística. Queen exacta no es representativa; BH-FDR por matriz y 999 permutaciones tienen limitaciones bajo dependencia espacial y resolución discreta. No se ha comprobado LISA con corte de distancia ni una corrección alternativa más conservadora. Los agrupamientos son exploratorios.
- PMTiles simplifica geometrías a zoom bajo y puede omitir manzanas pequeñas; todos los IDs se conservan a zoom 15. Los análisis utilizan geometrías originales.
- Rendimiento local no garantiza velocidad en Internet. La red binaria se descarga al simular; el fallback del worker puede bloquear temporalmente la interfaz.
- Validación de rutas: prueba funcional con ganancias positivas a 5 minutos y recorrido visual plausible. No auditoría exhaustiva de calles ni comprobación en terreno.

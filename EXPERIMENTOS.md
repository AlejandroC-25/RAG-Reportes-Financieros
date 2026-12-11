# Registro de experimentos

Evaluación: 5 preguntas sobre el reporte 3T26 de Cemex (4 con dato + 1 trampa).
R = el dato correcto llegó al modelo. G = la respuesta contiene el dato correcto.

| # | Experimento | Modelo | R | G | Conclusión |
|---|---|---|---|---|---|
| 0 | Línea base: fragmentos de 800 caracteres | qwen2.5:7b | 3/4 | 2/5 | Los fragmentos pierden país, columnas y unidades |
| 1 | Un fragmento por página + contexto de 8k | qwen2.5:7b | 4/4 | 3/5 | Arregla el país y la recuperación; quedan errores de columna |
| 2 | Regla en el prompt para leer columnas | qwen2.5:7b | 4/4 | 3/5 | Sin efecto: el modelo sigue la regla pero lee mal la fila |
| 3 | Modelo más grande | qwen2.5:14b | 4/4 | 4/5* | Arregla la pregunta 1, no la 3. Inestable en 8 GB de VRAM (errores 500) |
| 5 | Filtro por empresa (detectada en la pregunta, según el nombre del archivo) | qwen2.5:7b | 5/8 | 5/10 | Resuelve la mezcla de empresas (pregunta 10) sin afectar las demás |
| 6 | Set corregido: 11 preguntas (Cemex, Arca, Bimbo) | qwen2.5:7b | 6/8 | 7/11 | Arca distingue trimestre vs. semestre cuando el periodo está en el texto: el problema de Cemex es el formato de tabla |

**Limitación conocida: datos en gráficas.** El % de ventas de Bimbo por región (44.6% Norteamérica) aparece solo en una gráfica del informe; el texto de las gráficas no se extrae del PDF.

*Mejor caso combinando corridas; descartado por inestabilidad.

**Pendiente:** las tablas con varios grupos de columnas por periodo se leen mal.
Siguiente hipótesis: transformarlas en texto explícito al indexar.

## Pendientes detectados
- Tablas con varios grupos de columnas por periodo (Cemex): el modelo toma la columna equivocada.
- Datos que solo aparecen en gráficas: no se extraen del PDF.
- Normalización Unicode de acentos en el texto extraído.
- Menú lateral repetido en cada página del informe de Bimbo (ruido).


- Preguntas comparativas entre empresas: una sola búsqueda trae fragmentos de una sola empresa
  (ej. "¿qué empresa tuvo mayor margen?" comparó regiones de Cemex). Solución futura:
  descomponer la pregunta en una búsqueda por empresa.
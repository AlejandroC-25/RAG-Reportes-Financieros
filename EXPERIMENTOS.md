# Registro de experimentos

Evaluación: 5 preguntas sobre el reporte 3T26 de Cemex (4 con dato + 1 trampa).
R = el dato correcto llegó al modelo. G = la respuesta contiene el dato correcto.

| # | Experimento | Modelo | R | G | Conclusión |
|---|---|---|---|---|---|
| 0 | Línea base: fragmentos de 800 caracteres | qwen2.5:7b | 3/4 | 2/5 | Los fragmentos pierden país, columnas y unidades |
| 1 | Un fragmento por página + contexto de 8k | qwen2.5:7b | 4/4 | 3/5 | Arregla el país y la recuperación; quedan errores de columna |
| 2 | Regla en el prompt para leer columnas | qwen2.5:7b | 4/4 | 3/5 | Sin efecto: el modelo sigue la regla pero lee mal la fila |
| 3 | Modelo más grande | qwen2.5:14b | 4/4 | 4/5* | Arregla la pregunta 1, no la 3. Inestable en 8 GB de VRAM (errores 500) |

*Mejor caso combinando corridas; descartado por inestabilidad.

**Pendiente:** las tablas con varios grupos de columnas por periodo se leen mal.
Siguiente hipótesis: transformarlas en texto explícito al indexar.
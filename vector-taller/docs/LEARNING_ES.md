# Guía de aprendizaje

Rust lee UTF-8 mediante read_to_string. Result obliga a tratar errores; HashSet detecta identificadores y textos duplicados. Prueba a copiar una fila en un archivo temporal y ejecutar la ingesta: debe salir con error sin emitir un corpus parcial.

C++ representa cada documento mediante un mapa disperso de frecuencias. Una palabra rara tiene mayor IDF que una habitual. El producto escalar de vectores normalizados mide similitud coseno. Si no hay coincidencia, el motor devuelve cero resultados.

Recall@3 es la proporción de consultas cuya ficha esperada está entre las tres primeras. MRR@3 promedia el inverso de la posición (cero si no aparece). Compara las dos métricas: pasar de posición tres a uno mejora MRR aunque recall sea constante.

Ejercicio: escribe cinco consultas nuevas antes de modificar el glosario. Evalúalas con ambos métodos. Explica por qué «recoger» puede significar defecto o técnica intencional. Conserva el conjunto anterior para medir regresiones.

## Evolución 2–5

2.0: la SVD aproxima la matriz término-documento mediante UΣVᵀ. Proyectamos la consulta en las primeras 24 direcciones de V; los trigramas permiten compartir información entre palabras con raíces similares.
3.0: cada hiperplano asigna un bit según el signo del producto escalar. La distancia de Hamming selecciona 12 candidatos; la similitud coseno los ordena. El archivo NPZ conserva parámetros y huella del corpus.
4.0: recuperamos evidencia literal con referencia a la ficha. Si el score es inferior a .45, la respuesta se abstiene. No hay generación LLM ni confianza calibrada.
5.0: una API local une el motor C++ y el índice denso, con una interfaz web accesible. El ejercicio siguiente consiste en crear consultas independientes con un experto y medir el porcentaje de evidencia correcta y abstenciones.

# Guía de aprendizaje

Rust lee UTF-8 mediante read_to_string. Result obliga a tratar errores; HashSet detecta identificadores y textos duplicados. Prueba a copiar una fila en un archivo temporal y ejecutar la ingesta: debe salir con error sin emitir un corpus parcial.

C++ representa cada documento mediante un mapa disperso de frecuencias. Una palabra rara tiene mayor IDF que una habitual. El producto escalar de vectores normalizados mide similitud coseno. Si no hay coincidencia, el motor devuelve cero resultados.

Recall@3 es la proporción de consultas cuya ficha esperada está entre las tres primeras. MRR@3 promedia el inverso de la posición (cero si no aparece). Compara las dos métricas: pasar de posición tres a uno mejora MRR aunque recall sea constante.

Ejercicio: escribe cinco consultas nuevas antes de modificar el glosario. Evalúalas con ambos métodos. Explica por qué «recoger» puede significar defecto o técnica intencional. Conserva el conjunto anterior para medir regresiones.
